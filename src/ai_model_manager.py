
import os
import cv2
import numpy as np
import joblib
import pandas as pd
import base64
from ultralytics import YOLO
from utils.feature_extractor import extract_features

from dotenv import load_dotenv
from inference_sdk import InferenceHTTPClient

load_dotenv()

try:
    import tensorflow as tf
except ImportError:
    tf = None

class RockfallAIPipeline:
    def __init__(self):
        self.models_dir = os.path.join(os.getcwd(), 'models')
        self.yolo_model = None
        self.cnn_model = None
        self.unet_model = None
        self.rf_model = None
        self.load_models()

    def load_models(self):
        # 1. YOLOv8 (Object Detection)
        yolo_path = os.path.join(self.models_dir, 'yolov8n.pt')
        try:
            self.yolo_model = YOLO(yolo_path) 
            # Force GPU if available (optional)
            # if torch.cuda.is_available(): self.yolo_model.to('cuda')
            print(f"✅ YOLOv8 loaded from {yolo_path}")
        except Exception as e:
            print(f"❌ Error loading YOLOv8: {e}")

        # 2. CNN (Severity Classifier) - Legacy, maybe skip for now

        # 3. U-Net (Segmentation)
        unet_path = os.path.join(self.models_dir, "unet_crack_segmentation.h5")
        if tf and os.path.exists(unet_path):
            try:
                self.unet_model = tf.keras.models.load_model(unet_path)
                print("✅ U-Net loaded")
            except Exception as e:
                print(f"❌ Error loading U-Net: {e}")
        else:
            if not tf:
                print("ℹ️  TensorFlow not detected. Using optimized Edge Detection for segmentation.")
            else:
                print(f"⚠️ U-Net weights not found at {unet_path}. Using Simulation.")

        # 4. Random Forest (Risk Scoring)
        rf_path = os.path.join(self.models_dir, "Rockfall_RandomForest_Model.pkl")
        if os.path.exists(rf_path):
            try:
                self.rf_model = joblib.load(rf_path)
                print(f"✅ Random Forest loaded from {rf_path}")
            except Exception as e:
                print(f"⚠️ Error loading Random Forest: {e}")


    def process_frame(self, frame):
        """
        Process a single video frame for live feed.
        """
        results = self._local_inference(frame)
        # Results contain 'risk_level' and modified 'image_array' (if we draw on it inside)
        # Actually _local_inference draws on the passed image ??
        # Let's verify _local_inference logic below.
        return results["processed_image"], results

    def run_pipeline(self, image_path):
        """
        Runs the local AI pipeline on a file.
        """
        img = cv2.imread(image_path)
        if img is None:
            return {"error": "Could not read image"}
            
        results = self._local_inference(img)
        
        # Encode for API response
        _, buffer = cv2.imencode('.png', results["processed_image"])
        results["image_b64"] = base64.b64encode(buffer).decode('utf-8')
        del results["processed_image"] # Don't send array in JSON
        
        return results

    def _local_inference(self, img):
        """
        Shared logic for local inference (Frame or File).
        Modifies 'img' in-place with annotations.
        """
        results = {
            "risk_score": 0,
            "risk_level": "Low",
            "alert": False,
            "pipeline_stages": [],
            "processed_image": img,
            "detection": "None",
            "classification": "Pending",
            "segmentation": "None",
            "features": "Pending"
        }
        
        # Default Logic if models missing
        if not self.yolo_model:
            results["pipeline_stages"].append("Models not loaded. No analysis.")
            return results

        # 1. YOLO Detection
        # Run inference (stream=True for speed if video, but generic here)
        yolo_results = self.yolo_model(img, verbose=False)
        
        max_risk = 0
        detections = []
        
        if len(yolo_results) > 0 and len(yolo_results[0].boxes) > 0:
            results["detection"] = f"YOLOv8: {len(yolo_results[0].boxes)} objects"
            for box in yolo_results[0].boxes:
                # Box
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                conf = float(box.conf[0])
                cls = int(box.cls[0]) # 0=Crack usually in my custom model, or 'rock' depending on training
                
                # Extract ROI
                roi = img[y1:y2, x1:x2]
                if roi.size == 0: continue
                
                # 2. Risk Assessment (Size + U-Net)
                area = (x2 - x1) * (y2 - y1)
                
                # U-Net Check (if available and ROI valid)
                crack_pixels_ratio = 0.0
                if self.unet_model and area > 100: # Don't run on tiny boxes
                    try:
                        # Preprocess for U-Net (128x128 typically)
                        u_input = cv2.resize(roi, (128, 128))
                        u_input = u_input / 255.0
                        u_input = np.expand_dims(u_input, axis=0)
                        
                        mask = self.unet_model.predict(u_input, verbose=0)[0] # (128,128,1)
                        mask = (mask > 0.5).astype(np.uint8)
                        
                        crack_pixels = np.sum(mask)
                        crack_pixels_ratio = crack_pixels / (128*128)
                        results["segmentation"] = "U-Net Mask Generated"
                        results["classification"] = "CNN/U-Net Logic"
                        
                        # Resize mask back to ROI size to draw
                        mask_full = cv2.resize(mask, (x2-x1, y2-y1))
                        
                        # Create colored overlay? Or contours?
                        # Contours is cleaner
                        contours, _ = cv2.findContours(mask_full, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                        
                    except:
                        crack_pixels_ratio = 0.0
                        contours = []
                else:
                    # Fallback Edge Detection
                    gray_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
                    edges = cv2.Canny(gray_roi, 50, 150)
                    white_pixels = cv2.countNonZero(edges)
                    crack_pixels_ratio = white_pixels / (roi.shape[0] * roi.shape[1])
                    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                    results["segmentation"] = "Edge Detection Fallback"
                    results["classification"] = "Heuristic Logic"
                
                results["features"] = f"Area: {area:.0f}, Ratio: {crack_pixels_ratio:.2f}"


                # Determine Risk
                # Heuristic: Large Ratio or Large Area or High Conf
                current_risk = "Low"
                color = (0, 255, 0) # Green
                risk_score = 20

                if crack_pixels_ratio > 0.25 or area > 35000:
                    current_risk = "High"
                    color = (0, 0, 255) # Red
                    risk_score = 85
                elif crack_pixels_ratio > 0.05 or area > 8000:
                    current_risk = "Medium"
                    color = (0, 165, 255) # Orange
                    risk_score = 55
                    
                # Update Global Max
                if risk_score > max_risk:
                    max_risk = risk_score
                
                # Draw Visuals
                # Draw Bounding Box (Rectangle) as requested
                cv2.rectangle(img, (x1, y1), (x2, y2), color, 3)
                
                # Add Label
                cv2.putText(img, f"{current_risk} ({risk_score}%)", (x1, y1 - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

                # Optional: Contours (disabled to focus on rectangles)
                # cv2.drawContours(img, contours, -1, color, 2, offset=(x1, y1))
                
        else:
            # Fallback: Use Edge Detection if YOLO generates no boxes
            # This ensures we always show *something* for cracks that YOLO misses (common with generic models)
            results["detection"] = "Fallback: Edge Detection"
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            # Blur to remove noise
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            # Edge Detection
            edges = cv2.Canny(blurred, 50, 150)
            
            # Dilate to close gaps in cracks
            kernel = np.ones((3,3), np.uint8)
            edges_dilated = cv2.dilate(edges, kernel, iterations=1)
            
            contours, _ = cv2.findContours(edges_dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for cnt in contours:
                area = cv2.contourArea(cnt)
                if area < 100: continue # Skip very small noise, but allow Low Risk cracks
                
                # Get Bounding Box from Edge Contour
                x, y, w, h = cv2.boundingRect(cnt)
                
                # Metrics
                edge_pixels = cv2.contourArea(cnt) # Number of white pixels in edge
                box_area = w * h
                
                current_risk = "Low"
                color = (0, 255, 0) # Green
                risk_score = 30
                
                # Logic Tuning (Prioritize Edge Density over just Box Size)
                # Fix: Medium showing High -> Increased High threshold
                # Fix: High showing Medium -> Lowered High 'edge' threshold slightly but kept it above Medium
                
                if edge_pixels > 2000 or (box_area > 60000 and edge_pixels > 800):
                    current_risk = "High"
                    color = (0, 0, 255) # Red
                    risk_score = 90
                elif edge_pixels > 500 or (box_area > 15000 and edge_pixels > 200):
                    current_risk = "Medium"
                    color = (0, 165, 255) # Orange
                    risk_score = 60
                
                if risk_score > max_risk:
                    max_risk = risk_score
                    
                # Draw Visuals (Rectangle)
                cv2.rectangle(img, (x, y), (x + w, y + h), color, 3)
                cv2.putText(img, f"{current_risk} ({int(edge_pixels)})", (x, y - 5), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        # Finalize Results
        results["risk_score"] = max_risk
        if max_risk > 75:
            results["risk_level"] = "High"
            results["alert"] = True
            results["action"] = "TRIGGER_ALERT"
        elif max_risk > 40:
            results["risk_level"] = "Medium"
            results["action"] = "SHOW_WARNING"
        else:
            results["risk_level"] = "Low"
            results["action"] = "NONE"
            
        results["pipeline_stages"].append(f"Local Inference Complete. Risk: {results['risk_level']}")
        
        return results

# Singleton instance
pipeline = RockfallAIPipeline()


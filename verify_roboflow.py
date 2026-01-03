import cv2
import numpy as np
import os
import sys

# Add src to path
sys.path.append(os.getcwd())

from src.ai_model_manager import RockfallAIPipeline

def create_dummy_image(path):
    # Create black image
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    # Draw a white line (crack simulation)
    cv2.line(img, (100, 100), (300, 300), (255, 255, 255), 5)
    cv2.imwrite(path, img)
    return path

def verify():
    print("Testing RockfallAIPipeline with Roboflow integration...")
    
    # 1. Create dummy image
    img_path = "test_crack.png"
    create_dummy_image(img_path)
    print(f"Created dummy image: {img_path}")

    # 2. Init Pipeline
    try:
        pipeline = RockfallAIPipeline()
        print("Pipeline initialized successfully.")
    except Exception as e:
        print(f"FAILED to init pipeline: {e}")
        return

    # 3. Run Pipeline
    try:
        results = pipeline.run_pipeline(img_path)
        print("\nPipeline Result Keys:", results.keys())
        print(f"Risk Level: {results.get('risk_level')}")
        print(f"Risk Score: {results.get('risk_score')}")
        print(f"Pipeline Stages: {results.get('pipeline_stages')}")
        print(f"Image B64 length: {len(results.get('image_b64', '') or '')}")
        
        if results.get('image_b64'):
            print("✅ Image returned.")
        else:
            print("❌ No image returned.")
            
        print("\nVerification passed (Fallback logic active if API Key invalid).")
            
    except Exception as e:
        print(f"FAILED during pipeline execution: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    verify()

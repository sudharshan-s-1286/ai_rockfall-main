import cv2
import numpy as np
import os
import random

def create_medium_risk_image():
    # 640x480 background (Light Gray wall simulation)
    img = np.full((480, 640, 3), 220, dtype=np.uint8)
    
    # Add some noise to background to make it realistic but not too noisy for Canny
    noise = np.random.normal(0, 5, img.shape).astype(np.uint8)
    img = cv2.add(img, noise)
    
    # Draw a crack
    # Medium risk logic (from ai_model_manager.py): 
    #   edge_pixels > 500 OR (box_area > 15000 and edge_pixels > 200)
    #   AND must be less than High Risk thresholds (edge_pixels > 2000)
    
    # We aim for ~1000 edge pixels.
    # A line of length L has roughly 2*L edge pixels (two sides).
    # So we need a total line length of approx 500 pixels.
    
    pts = []
    start_x, start_y = 150, 100
    pts.append((start_x, start_y))
    
    current_x, current_y = start_x, start_y
    
    # Create a jagged path diagonally
    # Reduced steps to 8 to avoid High Risk ( > 2000 pixels)
    for i in range(8):
        current_x += random.randint(15, 35)
        current_y += random.randint(15, 35)
        pts.append((current_x, current_y))
        
    # Draw the main crack
    for i in range(len(pts) - 1):
        # vary thickness slightly, keep it thin
        thickness = 2
        cv2.line(img, pts[i], pts[i+1], (40, 40, 40), thickness)
        
    # Removed branch to keep pixel count lower

    os.makedirs("outputs", exist_ok=True)
    filename = "outputs/generated_medium_risk.png"
    cv2.imwrite(filename, img)
    print(f"Generated {filename}")
    
    # --- Verify with exact logic from src/ai_model_manager.py ---
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    
    # Dilate (as done in the pipeline)
    kernel = np.ones((3,3), np.uint8)
    edges_dilated = cv2.dilate(edges, kernel, iterations=1)
    
    # Find contours to get specific crack metrics
    contours, _ = cv2.findContours(edges_dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    total_edge_pixels = 0
    max_risk = "Low"
    
    print("\n--- Verification Analysis ---")
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < 100: continue
        
        x, y, w, h = cv2.boundingRect(cnt)
        box_area = w * h
        edge_pixels = cv2.contourArea(cnt) # In contour terms (approx)
        
        # Recalculate edge pixels strictly like the pipeline might (countNonZero on mask)
        # But pipeline uses contourArea(cnt) as 'edge_pixels' variable name in fallback logic
        # "edge_pixels = cv2.contourArea(cnt)" -> This is actually the area of the contour (which is the dilated edge)
        
        print(f"Contour: BoxArea={box_area}, EdgeArea={edge_pixels}")
        
        if edge_pixels > 2000 or (box_area > 60000 and edge_pixels > 800):
            print("  -> Would trigger HIGH")
            max_risk = "High"
        elif edge_pixels > 500 or (box_area > 15000 and edge_pixels > 200):
            print("  -> Would trigger MEDIUM")
            if max_risk != "High": max_risk = "Medium"
        else:
            print("  -> Would trigger LOW")
            
    print(f"\nExpected Risk Level: {max_risk}")

if __name__ == "__main__":
    create_medium_risk_image()

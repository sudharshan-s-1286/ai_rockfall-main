
from src.ai_model_manager import pipeline
import cv2
import numpy as np
import os

def test_pipeline():
    print("🚀 Starting AI Pipeline Verification...")
    
    # Create a dummy image with a white rectangle (simulating a crack)
    dummy_img = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.rectangle(dummy_img, (200, 200), (400, 300), (255, 255, 255), -1)
    
    test_path = "outputs/test_crack.png"
    os.makedirs("outputs", exist_ok=True)
    cv2.imwrite(test_path, dummy_img)
    
    print(f"📸 Test image created at {test_path}")
    
    results = pipeline.run_pipeline(test_path)
    
    print("\n📊 Pipeline Results:")
    if "error" in results:
        print(f"❌ Error: {results['error']}")
        return

    print(f"Stage 1 (Detection): {results['detection']}")
    print(f"Stage 2 (Classification): {results['classification']}")
    print(f"Stage 3 (Segmentation): {results['segmentation']}")
    print(f"Stage 4 (Features): {results['features']}")
    print(f"Stage 5 (Risk Level): {results['risk_level']} (Score: {results['risk_score']}%)")
    print(f"Stage 6 (Action): {results['action']}")
    
    print("\n📜 Pipeline Logs:")
    for stage in results['pipeline_stages']:
        print(f"- {stage}")

    print("\n✅ Verification Complete.")

if __name__ == "__main__":
    test_pipeline()

import cv2
import requests
import base64
import numpy as np
import os

BASE_URL = "http://127.0.0.1:5000"

def test_local_pipeline():
    print(f"Testing Local Pipeline against {BASE_URL}...")
    
    # Create a synthetic image for testing
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.rectangle(img, (100, 100), (300, 300), (100, 100, 100), -1) # Rock
    cv2.line(img, (120, 120), (280, 280), (0, 0, 0), 2) # Crack
    
    output_path = "temp_test_local.png"
    cv2.imwrite(output_path, img)
    
    try:
        with open(output_path, 'rb') as f:
            files = {'image': f}
            response = requests.post(f"{BASE_URL}/api/ai/analyze", files=files)
            
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print("Response Data:")
            print(f"  Risk Level: {data.get('risk_level')}")
            print(f"  Risk Score: {data.get('risk_score')}")
            print(f"  Pipeline Stages: {data.get('pipeline_stages')}")
            
            if data.get('image_b64'):
                print("  ✅ Image B64 received (Visualization present)")
                # Decode to verify
                # img_data = base64.b64decode(data['image_b64'])
                # nparr = np.frombuffer(img_data, np.uint8)
                # res_img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                # cv2.imwrite("temp_test_result.png", res_img)
            else:
                print("  ❌ No output image received")
        else:
            print(f"Request failed: {response.text}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        if os.path.exists(output_path):
            os.remove(output_path)

if __name__ == "__main__":
    test_local_pipeline()


import requests
import json

BASE_URL = "http://localhost:5000"

def test_live_detection():
    print("🧪 Testing Live Detection API...")
    try:
        response = requests.post(f"{BASE_URL}/api/ai/analyze_live")
        data = response.json()
        print(f"Status Code: {response.status_code}")
        print(f"Response Keys: {list(data.keys())}")
        if "error" in data:
            print(f"❌ Error: {data['error']}")
        else:
            print(f"✅ Detection: {data.get('detection')}")
            print(f"✅ Risk Level: {data.get('risk_level')} ({data.get('risk_score')}%)")
            print(f"✅ Image B64 Length: {len(data.get('image_b64', ''))}")
            print(f"✅ Pipeline Stages: {len(data.get('pipeline_stages', []))}")
    except Exception as e:
        print(f"❌ Exception: {e}")

def test_arduino_endpoints():
    print("\n🧪 Testing Arduino Endpoints...")
    try:
        # Test Alert
        response = requests.post(f"{BASE_URL}/api/arduino/alert")
        print(f"Alert Response: {response.json()}")
        
        # Test Stop
        response = requests.post(f"{BASE_URL}/api/arduino/stop")
        print(f"Stop Response: {response.json()}")
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    test_live_detection()
    test_arduino_endpoints()

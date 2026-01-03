
import requests
import time

BASE_URL = "http://localhost:5000"

def test_camera_controls():
    print("=" * 60)
    print("CAMERA CONTROL TESTING")
    print("=" * 60)
    
    # Test 1: Get initial status
    print("\n1️⃣ Testing GET /api/camera/status (initial state)")
    r = requests.get(f"{BASE_URL}/api/camera/status")
    print(f"   Status: {r.status_code}")
    print(f"   Response: {r.json()}")
    
    # Test 2: Start camera
    print("\n2️⃣ Testing POST /api/camera/start")
    r = requests.post(f"{BASE_URL}/api/camera/start")
    result = r.json()
    print(f"   Status: {r.status_code}")
    print(f"   Success: {result.get('success')}")
    print(f"   Message: {result.get('message')}")
    
    time.sleep(1)
    
    # Test 3: Check status after start
    print("\n3️⃣ Testing GET /api/camera/status (after start)")
    r = requests.get(f"{BASE_URL}/api/camera/status")
    status = r.json()
    print(f"   Active: {status.get('active')}")
    print(f"   Device Index: {status.get('device_index')}")
    
    # Test 4: Try live detection with camera ON
    print("\n4️⃣ Testing live detection with camera ON")
    r = requests.post(f"{BASE_URL}/api/ai/analyze_live")
    result = r.json()
    if "error" in result:
        print(f"   ❌ Error: {result['error']}")
    else:
        print(f"   ✅ Risk Level: {result.get('risk_level')}")
        print(f"   ✅ Risk Score: {result.get('risk_score')}")
    
    time.sleep(1)
    
    # Test 5: Stop camera
    print("\n5️⃣ Testing POST /api/camera/stop")
    r = requests.post(f"{BASE_URL}/api/camera/stop")
    result = r.json()
    print(f"   Status: {r.status_code}")
    print(f"   Success: {result.get('success')}")
    print(f"   Message: {result.get('message')}")
    
    time.sleep(1)
    
    # Test 6: Check status after stop
    print("\n6️⃣ Testing GET /api/camera/status (after stop)")
    r = requests.get(f"{BASE_URL}/api/camera/status")
    status = r.json()
    print(f"   Active: {status.get('active')}")
    
    # Test 7: Try live detection with camera OFF
    print("\n7️⃣ Testing live detection with camera OFF (should fail gracefully)")
    r = requests.post(f"{BASE_URL}/api/ai/analyze_live")
    result = r.json()
    if "error" in result:
        print(f"   ✅ Expected error: {result['error']}")
    else:
        print(f"   ❌ Unexpected success - camera should be OFF")
    
    # Test 8: Multiple ON/OFF cycles
    print("\n8️⃣ Testing multiple ON/OFF cycles")
    for i in range(3):
        print(f"   Cycle {i+1}:")
        requests.post(f"{BASE_URL}/api/camera/start")
        time.sleep(0.5)
        status = requests.get(f"{BASE_URL}/api/camera/status").json()
        print(f"     - After START: Active = {status.get('active')}")
        
        requests.post(f"{BASE_URL}/api/camera/stop")
        time.sleep(0.5)
        status = requests.get(f"{BASE_URL}/api/camera/status").json()
        print(f"     - After STOP: Active = {status.get('active')}")
    
    print("\n" + "=" * 60)
    print("✅ ALL TESTS COMPLETED")
    print("=" * 60)

if __name__ == "__main__":
    test_camera_controls()


import requests
import time
import os

BASE_URL = "http://127.0.0.1:5000"

def print_section(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def test_server_health():
    print_section("TEST 1: Server Health Check")
    try:
        r = requests.get(BASE_URL, timeout=10)
        print(f"✅ Server is running")
        print(f"   Status Code: {r.status_code}")
        return True
    except Exception as e:
        print(f"❌ Server not accessible: {e}")
        return False

def test_camera_status_api():
    print_section("TEST 2: Camera Status API")
    try:
        r = requests.get(f"{BASE_URL}/api/camera/status")
        data = r.json()
        print(f"✅ GET /api/camera/status")
        print(f"   Active: {data.get('active')}")
        print(f"   Device Index: {data.get('device_index')}")
        return True
    except Exception as e:
        print(f"❌ Camera status API failed: {e}")
        return False

def test_camera_start():
    print_section("TEST 3: Camera Start")
    try:
        r = requests.post(f"{BASE_URL}/api/camera/start")
        data = r.json()
        print(f"✅ POST /api/camera/start")
        print(f"   Success: {data.get('success')}")
        print(f"   Message: {data.get('message')}")
        if data.get('error'):
            print(f"   Error: {data.get('error')}")
        time.sleep(1)
        return data.get('success', False)
    except Exception as e:
        print(f"❌ Camera start failed: {e}")
        return False

def test_camera_stop():
    print_section("TEST 4: Camera Stop")
    try:
        r = requests.post(f"{BASE_URL}/api/camera/stop")
        data = r.json()
        print(f"✅ POST /api/camera/stop")
        print(f"   Success: {data.get('success')}")
        print(f"   Message: {data.get('message')}")
        time.sleep(1)
        return data.get('success', False)
    except Exception as e:
        print(f"❌ Camera stop failed: {e}")
        return False

def test_live_detection_with_camera_off():
    print_section("TEST 5: Live Detection (Camera OFF)")
    try:
        r = requests.post(f"{BASE_URL}/api/ai/analyze_live")
        data = r.json()
        if "error" in data:
            print(f"✅ Expected error received")
            print(f"   Error: {data['error']}")
            return True
        else:
            print(f"❌ Should have failed but got: {data}")
            return False
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

def test_live_detection_with_camera_on():
    print_section("TEST 6: Live Detection (Camera ON)")
    try:
        # Start camera first
        requests.post(f"{BASE_URL}/api/camera/start")
        time.sleep(1)
        
        r = requests.post(f"{BASE_URL}/api/ai/analyze_live")
        data = r.json()
        
        if "error" in data:
            print(f"⚠️  Detection returned error: {data['error']}")
            return False
        
        print(f"✅ Live detection successful")
        print(f"   Risk Level: {data.get('risk_level')}")
        print(f"   Risk Score: {data.get('risk_score')}%")
        print(f"   Detection: {bool(data.get('detection'))}")
        print(f"   Classification: {data.get('classification')}")
        print(f"   Pipeline Stages: {len(data.get('pipeline_stages', []))}")
        print(f"   Has Image B64: {bool(data.get('image_b64'))}")
        
        # Stop camera
        requests.post(f"{BASE_URL}/api/camera/stop")
        return True
    except Exception as e:
        print(f"❌ Live detection failed: {e}")
        return False

def test_image_upload():
    print_section("TEST 7: Image Upload Detection")
    try:
        # Create test image
        test_img = "outputs/test_large_crack.png"
        if not os.path.exists(test_img):
            print(f"⚠️  Test image not found: {test_img}")
            return False
        
        with open(test_img, 'rb') as f:
            files = {'image': f}
            r = requests.post(f"{BASE_URL}/api/ai/analyze", files=files)
        
        data = r.json()
        
        if "error" in data:
            print(f"❌ Upload detection error: {data['error']}")
            return False
        
        print(f"✅ Image upload detection successful")
        print(f"   Risk Level: {data.get('risk_level')}")
        print(f"   Risk Score: {data.get('risk_score')}%")
        print(f"   Classification: {data.get('classification')}")
        print(f"   Has Image B64: {bool(data.get('image_b64'))}")
        return True
    except Exception as e:
        print(f"❌ Image upload failed: {e}")
        return False

def test_arduino_endpoints():
    print_section("TEST 8: Arduino Control")
    try:
        # Test alert
        r = requests.post(f"{BASE_URL}/api/arduino/alert")
        data = r.json()
        print(f"✅ POST /api/arduino/alert")
        print(f"   Status: {data.get('status')}")
        
        time.sleep(1)
        
        # Test stop
        r = requests.post(f"{BASE_URL}/api/arduino/stop")
        data = r.json()
        print(f"✅ POST /api/arduino/stop")
        print(f"   Status: {data.get('status')}")
        return True
    except Exception as e:
        print(f"❌ Arduino endpoints failed: {e}")
        return False

def test_admin_activity():
    print_section("TEST 9: Admin Activity Logging")
    try:
        r = requests.get(f"{BASE_URL}/api/admin/activity")
        data = r.json()
        activities = data.get('activities', [])
        print(f"✅ GET /api/admin/activity")
        print(f"   Total Activities: {len(activities)}")
        if activities:
            print(f"   Latest: {activities[0].get('action')}")
        return True
    except Exception as e:
        print(f"❌ Admin activity failed: {e}")
        return False

def test_events_api():
    print_section("TEST 10: Events API")
    try:
        r = requests.get(f"{BASE_URL}/api/events")
        data = r.json()
        events = data.get('events', [])
        print(f"✅ GET /api/events")
        print(f"   Total Events: {len(events)}")
        return True
    except Exception as e:
        print(f"❌ Events API failed: {e}")
        return False

def test_camera_multiple_cycles():
    print_section("TEST 11: Multiple Camera ON/OFF Cycles")
    try:
        for i in range(3):
            print(f"\n  Cycle {i+1}:")
            
            # Start
            r = requests.post(f"{BASE_URL}/api/camera/start")
            if not r.json().get('success'):
                print(f"    ❌ Start failed")
                return False
            print(f"    ✅ Camera started")
            
            time.sleep(0.5)
            
            # Check status
            r = requests.get(f"{BASE_URL}/api/camera/status")
            if not r.json().get('active'):
                print(f"    ❌ Camera not active after start")
                return False
            
            # Stop
            r = requests.post(f"{BASE_URL}/api/camera/stop")
            if not r.json().get('success'):
                print(f"    ❌ Stop failed")
                return False
            print(f"    ✅ Camera stopped")
            
            time.sleep(0.5)
            
            # Check status
            r = requests.get(f"{BASE_URL}/api/camera/status")
            if r.json().get('active'):
                print(f"    ❌ Camera still active after stop")
                return False
        
        print(f"\n✅ All cycles completed successfully")
        return True
    except Exception as e:
        print(f"❌ Multiple cycles failed: {e}")
        return False

def run_all_tests():
    print("\n" + "🧪" * 35)
    print("  COMPREHENSIVE END-TO-END TESTING")
    print("🧪" * 35)
    
    results = []
    
    # Run all tests
    results.append(("Server Health", test_server_health()))
    results.append(("Camera Status API", test_camera_status_api()))
    results.append(("Camera Start", test_camera_start()))
    results.append(("Camera Stop", test_camera_stop()))
    results.append(("Live Detection (OFF)", test_live_detection_with_camera_off()))
    results.append(("Live Detection (ON)", test_live_detection_with_camera_on()))
    results.append(("Image Upload", test_image_upload()))
    results.append(("Arduino Control", test_arduino_endpoints()))
    results.append(("Admin Activity", test_admin_activity()))
    results.append(("Events API", test_events_api()))
    results.append(("Multiple Cycles", test_camera_multiple_cycles()))
    
    # Summary
    print_section("TEST SUMMARY")
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print(f"\n{'=' * 70}")
    print(f"  TOTAL: {passed}/{total} tests passed ({int(passed/total*100)}%)")
    print(f"{'=' * 70}\n")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)

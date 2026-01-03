
import requests
import os
import time

BASE_URL = "http://localhost:5000"

def test_image_upload_detection():
    print("=" * 70)
    print("  AI DIAGNOSTIC SECTION - IMAGE UPLOAD TEST")
    print("=" * 70)
    
    # Test with generated crack image
    test_image = "C:/Users/sudha/.gemini/antigravity/brain/da30885c-0cac-4452-b7d7-433a9750106f/crack_test_image.png"
    
    if not os.path.exists(test_image):
        print(f"❌ Test image not found: {test_image}")
        return False
    
    print(f"\n📤 Uploading test image: {os.path.basename(test_image)}")
    
    try:
        with open(test_image, 'rb') as f:
            files = {'image': f}
            response = requests.post(f"{BASE_URL}/api/ai/analyze", files=files)
        
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ Upload failed with status {response.status_code}")
            print(f"   Response: {response.text}")
            return False
        
        data = response.json()
        
        if "error" in data:
            print(f"❌ Error in response: {data['error']}")
            return False
        
        print(f"\n✅ IMAGE UPLOAD SUCCESSFUL")
        print(f"\n📊 AI PIPELINE RESULTS:")
        print(f"   {'=' * 60}")
        
        # Stage 1: Detection
        detection = data.get('detection')
        if detection:
            print(f"   Stage 1 (YOLOv8): ✅ Crack Detected")
            print(f"      - Confidence: {detection.get('confidence', 0):.2%}")
            print(f"      - Bounding Box: {detection.get('bbox')}")
        else:
            print(f"   Stage 1 (YOLOv8): ⚠️  No Crack Detected")
        
        # Stage 2: Classification
        classification = data.get('classification', 'Unknown')
        print(f"   Stage 2 (CNN): {classification}")
        
        # Stage 3: Segmentation
        seg = data.get('segmentation', {})
        print(f"   Stage 3 (U-Net):")
        print(f"      - Area: {seg.get('area_px', 0):.0f} px²")
        print(f"      - Width: {seg.get('width_px', 0):.0f} px")
        print(f"      - Height: {seg.get('height_px', 0):.0f} px")
        
        # Stage 4: Features
        features = data.get('features', {})
        print(f"   Stage 4 (Features):")
        print(f"      - Crack Density: {features.get('crack_density', 0):.3f}")
        print(f"      - Orientation: {features.get('orientation', 0):.1f}°")
        print(f"      - L/W Ratio: {features.get('length_width_ratio', 0):.2f}")
        
        # Stage 5: Risk Scoring
        risk_level = data.get('risk_level', 'Unknown')
        risk_score = data.get('risk_score', 0)
        print(f"   Stage 5 (Risk): {risk_level} ({risk_score}%)")
        
        # Stage 6: Action
        action = data.get('action', 'NONE')
        print(f"   Stage 6 (Action): {action}")
        
        # Pipeline Stages
        stages = data.get('pipeline_stages', [])
        print(f"\n   Pipeline Stages Completed: {len(stages)}/6")
        for stage in stages:
            print(f"      • {stage}")
        
        # Image B64
        has_image = bool(data.get('image_b64'))
        print(f"\n   Image B64 Returned: {'✅ Yes' if has_image else '❌ No'}")
        if has_image:
            img_len = len(data.get('image_b64', ''))
            print(f"   Image Size: {img_len:,} characters (~{img_len//1024}KB)")
        
        print(f"   {'=' * 60}")
        
        # Verify all stages completed
        if len(stages) == 6:
            print(f"\n✅ ALL 6 STAGES COMPLETED SUCCESSFULLY")
            return True
        else:
            print(f"\n⚠️  Only {len(stages)}/6 stages completed")
            return False
            
    except Exception as e:
        print(f"❌ Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_live_camera_detection():
    print("\n" + "=" * 70)
    print("  AI DIAGNOSTIC SECTION - LIVE CAMERA TEST")
    print("=" * 70)
    
    # First, start the camera
    print("\n📹 Starting camera...")
    try:
        r = requests.post(f"{BASE_URL}/api/camera/start")
        result = r.json()
        if not result.get('success'):
            print(f"❌ Failed to start camera: {result.get('error', 'Unknown error')}")
            return False
        print(f"✅ Camera started: {result.get('message')}")
    except Exception as e:
        print(f"❌ Camera start failed: {e}")
        return False
    
    time.sleep(1)
    
    # Now test live detection
    print("\n🔍 Running live detection...")
    try:
        response = requests.post(f"{BASE_URL}/api/ai/analyze_live")
        
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ Live detection failed with status {response.status_code}")
            print(f"   Response: {response.text}")
            return False
        
        data = response.json()
        
        if "error" in data:
            print(f"❌ Error in response: {data['error']}")
            return False
        
        print(f"\n✅ LIVE DETECTION SUCCESSFUL")
        print(f"\n📊 AI PIPELINE RESULTS:")
        print(f"   {'=' * 60}")
        
        # Display results (same format as image upload)
        detection = data.get('detection')
        if detection:
            print(f"   Stage 1 (YOLOv8): ✅ Crack Detected")
            print(f"      - Confidence: {detection.get('confidence', 0):.2%}")
        else:
            print(f"   Stage 1 (YOLOv8): ⚠️  No Crack Detected")
        
        print(f"   Stage 2 (CNN): {data.get('classification', 'Unknown')}")
        
        seg = data.get('segmentation', {})
        print(f"   Stage 3 (U-Net): Area={seg.get('area_px', 0):.0f}px²")
        
        features = data.get('features', {})
        print(f"   Stage 4 (Features): Density={features.get('crack_density', 0):.3f}")
        
        risk_level = data.get('risk_level', 'Unknown')
        risk_score = data.get('risk_score', 0)
        print(f"   Stage 5 (Risk): {risk_level} ({risk_score}%)")
        
        print(f"   Stage 6 (Action): {data.get('action', 'NONE')}")
        
        stages = data.get('pipeline_stages', [])
        print(f"\n   Pipeline Stages: {len(stages)}/6")
        
        has_image = bool(data.get('image_b64'))
        print(f"   Image B64: {'✅ Yes' if has_image else '❌ No'}")
        
        print(f"   {'=' * 60}")
        
        # Stop camera
        print("\n📹 Stopping camera...")
        requests.post(f"{BASE_URL}/api/camera/stop")
        print("✅ Camera stopped")
        
        return len(stages) == 6
        
    except Exception as e:
        print(f"❌ Live detection failed: {e}")
        import traceback
        traceback.print_exc()
        # Try to stop camera anyway
        try:
            requests.post(f"{BASE_URL}/api/camera/stop")
        except:
            pass
        return False

if __name__ == "__main__":
    print("\n🧪" * 35)
    print("  COMPREHENSIVE AI DIAGNOSTIC TESTING")
    print("🧪" * 35)
    
    results = []
    
    # Test 1: Image Upload
    results.append(("Image Upload Detection", test_image_upload_detection()))
    
    # Test 2: Live Camera
    results.append(("Live Camera Detection", test_live_camera_detection()))
    
    # Summary
    print("\n" + "=" * 70)
    print("  TEST SUMMARY")
    print("=" * 70)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    print(f"\nTOTAL: {passed}/{total} tests passed ({int(passed/total*100)}%)")
    print("=" * 70 + "\n")
    
    exit(0 if passed == total else 1)

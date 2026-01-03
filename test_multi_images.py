
import requests
import os
import time

BASE_URL = "http://localhost:5000"

def test_image(image_path, test_name):
    """Test a single image through the AI diagnostic pipeline."""
    print("\n" + "=" * 70)
    print(f"  {test_name}")
    print("=" * 70)
    
    if not os.path.exists(image_path):
        print(f"❌ Image not found: {image_path}")
        return False
    
    print(f"\n📤 Uploading: {os.path.basename(image_path)}")
    print(f"   Size: {os.path.getsize(image_path):,} bytes")
    
    try:
        with open(image_path, 'rb') as f:
            files = {'image': f}
            response = requests.post(f"{BASE_URL}/api/ai/analyze", files=files)
        
        print(f"   Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ Upload failed")
            print(f"   Response: {response.text[:200]}")
            return False
        
        data = response.json()
        
        if "error" in data:
            print(f"❌ Error: {data['error']}")
            return False
        
        print(f"\n✅ ANALYSIS COMPLETE")
        print(f"\n📊 RESULTS:")
        print(f"   {'─' * 60}")
        
        # Detection
        detection = data.get('detection')
        if detection:
            print(f"   🎯 Detection: CRACK FOUND")
            print(f"      Confidence: {detection.get('confidence', 0):.1%}")
            bbox = detection.get('bbox', [])
            if bbox:
                print(f"      Bounding Box: [{bbox[0]:.0f}, {bbox[1]:.0f}, {bbox[2]:.0f}, {bbox[3]:.0f}]")
        else:
            print(f"   🎯 Detection: NO CRACK DETECTED")
        
        # Classification
        classification = data.get('classification', 'Unknown')
        severity_icon = {"Small": "🟢", "Medium": "🟡", "Large": "🔴"}.get(classification, "⚪")
        print(f"   {severity_icon} Classification: {classification}")
        
        # Segmentation
        seg = data.get('segmentation', {})
        if seg.get('area_px', 0) > 0:
            print(f"   📐 Segmentation:")
            print(f"      Area: {seg.get('area_px', 0):.0f} px²")
            print(f"      Dimensions: {seg.get('width_px', 0):.0f} × {seg.get('height_px', 0):.0f} px")
        
        # Features
        features = data.get('features', {})
        if features:
            print(f"   🔬 Features:")
            print(f"      Density: {features.get('crack_density', 0):.3f}")
            print(f"      Orientation: {features.get('orientation', 0):.1f}°")
            print(f"      L/W Ratio: {features.get('length_width_ratio', 0):.2f}")
        
        # Risk Assessment
        risk_level = data.get('risk_level', 'Unknown')
        risk_score = data.get('risk_score', 0)
        risk_icon = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(risk_level, "⚪")
        print(f"   {risk_icon} Risk: {risk_level} ({risk_score}%)")
        
        # Action
        action = data.get('action', 'NONE')
        action_icon = {"TRIGGER_ALERT": "🚨", "SHOW_WARNING": "⚠️", "NONE": "✅"}.get(action, "ℹ️")
        print(f"   {action_icon} Action: {action}")
        
        # Pipeline
        stages = data.get('pipeline_stages', [])
        print(f"\n   📋 Pipeline: {len(stages)}/6 stages completed")
        for i, stage in enumerate(stages, 1):
            print(f"      {i}. {stage}")
        
        # Image
        has_image = bool(data.get('image_b64'))
        img_size = len(data.get('image_b64', '')) if has_image else 0
        print(f"\n   🖼️  Image B64: {'✅ Yes' if has_image else '❌ No'}")
        if has_image:
            print(f"      Size: {img_size:,} chars (~{img_size//1024}KB)")
        
        print(f"   {'─' * 60}")
        
        # Determine success
        success = len(stages) >= 1  # At least stage 1 should complete
        if success:
            print(f"\n✅ TEST PASSED")
        else:
            print(f"\n❌ TEST FAILED - Pipeline incomplete")
        
        return success
        
    except Exception as e:
        print(f"\n❌ Exception: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("\n" + "🧪" * 35)
    print("  MULTI-IMAGE AI DIAGNOSTIC TESTING")
    print("🧪" * 35)
    
    # Test images
    test_images = [
        ("C:/Users/sudha/.gemini/antigravity/brain/da30885c-0cac-4452-b7d7-433a9750106f/crack_test_image_1766583178290.png", 
         "TEST 1: Diagonal Crack (Concrete Wall)"),
        ("C:/Users/sudha/.gemini/antigravity/brain/da30885c-0cac-4452-b7d7-433a9750106f/wall_crack_horizontal.png",
         "TEST 2: Horizontal Crack (Wall)"),
        ("C:/Users/sudha/.gemini/antigravity/brain/da30885c-0cac-4452-b7d7-433a9750106f/pavement_crack_network.png",
         "TEST 3: Network Cracks (Pavement)")
    ]
    
    results = []
    
    for image_path, test_name in test_images:
        # Find the actual file (might have timestamp)
        base_dir = os.path.dirname(image_path)
        base_name = os.path.basename(image_path).replace('.png', '')
        
        # Look for files matching the pattern
        if os.path.exists(image_path):
            actual_path = image_path
        else:
            # Try to find with timestamp
            import glob
            pattern = os.path.join(base_dir, base_name + "*.png")
            matches = glob.glob(pattern)
            if matches:
                actual_path = matches[0]
            else:
                print(f"\n❌ Could not find image: {image_path}")
                results.append((test_name, False))
                continue
        
        result = test_image(actual_path, test_name)
        results.append((test_name, result))
        
        time.sleep(1)  # Brief pause between tests
    
    # Summary
    print("\n" + "=" * 70)
    print("  FINAL SUMMARY")
    print("=" * 70)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    print(f"\n{'=' * 70}")
    print(f"  TOTAL: {passed}/{total} tests passed ({int(passed/total*100) if total > 0 else 0}%)")
    print(f"{'=' * 70}\n")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)

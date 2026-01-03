
import requests

# Test with a real-looking crack image
test_img = "C:/Users/sudha/.gemini/antigravity/brain/da30885c-0cac-4452-b7d7-433a9750106f/real_crack_photo.png"

print("Testing Risk Detection with Severe Crack Image...")

try:
    # Find the actual file
    import glob
    import os
    base_dir = os.path.dirname(test_img)
    pattern = os.path.join(base_dir, "real_crack_photo*.png")
    matches = glob.glob(pattern)
    
    if matches:
        actual_path = matches[0]
        print(f"Using: {os.path.basename(actual_path)}")
        
        with open(actual_path, 'rb') as f:
            r = requests.post('http://localhost:5000/api/ai/analyze', files={'image': f})
        
        print(f"\nStatus: {r.status_code}")
        
        if r.status_code == 200:
            data = r.json()
            print(f"\n✅ RESULTS:")
            print(f"   Detection: {bool(data.get('detection'))}")
            print(f"   Classification: {data.get('classification')}")
            print(f"   Risk Level: {data.get('risk_level')}")
            print(f"   Risk Score: {data.get('risk_score')}%")
            print(f"   Action: {data.get('action')}")
            print(f"\n   Pipeline Stages: {len(data.get('pipeline_stages', []))}/6")
            for stage in data.get('pipeline_stages', []):
                print(f"      • {stage}")
        else:
            print(f"❌ Failed: {r.text[:200]}")
    else:
        print(f"❌ Image not found")
except Exception as e:
    print(f"❌ Error: {e}")

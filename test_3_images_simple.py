
import requests

images = [
    "C:/Users/sudha/.gemini/antigravity/brain/da30885c-0cac-4452-b7d7-433a9750106f/crack_test_image_1766583178290.png",
    "C:/Users/sudha/.gemini/antigravity/brain/da30885c-0cac-4452-b7d7-433a9750106f/wall_crack_horizontal_1766583395822.png",
    "C:/Users/sudha/.gemini/antigravity/brain/da30885c-0cac-4452-b7d7-433a9750106f/pavement_crack_network_1766583427759.png"
]

for i, img_path in enumerate(images, 1):
    print(f"\n{'='*60}")
    print(f"TEST {i}: {img_path.split('/')[-1]}")
    print('='*60)
    
    try:
        with open(img_path, 'rb') as f:
            r = requests.post('http://localhost:5000/api/ai/analyze', files={'image': f})
        
        print(f"Status: {r.status_code}")
        
        if r.status_code == 200:
            data = r.json()
            print(f"✅ SUCCESS")
            print(f"   Detection: {bool(data.get('detection'))}")
            print(f"   Risk: {data.get('risk_level')} ({data.get('risk_score')}%)")
            print(f"   Stages: {len(data.get('pipeline_stages', []))}/6")
            print(f"   Has Image: {bool(data.get('image_b64'))}")
        else:
            print(f"❌ FAILED - Status {r.status_code}")
            print(f"   Response: {r.text[:200]}")
    except Exception as e:
        print(f"❌ ERROR: {e}")

print(f"\n{'='*60}\n")

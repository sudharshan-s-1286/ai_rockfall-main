
import requests
import glob
import os

# Test all crack images
base_dir = "C:/Users/sudha/.gemini/antigravity/brain/da30885c-0cac-4452-b7d7-433a9750106f"
crack_images = glob.glob(os.path.join(base_dir, "*crack*.png"))

print("=" * 70)
print("  TESTING RISK DETECTION WITH MULTIPLE CRACK IMAGES")
print("=" * 70)

for img_path in crack_images[:3]:  # Test first 3
    print(f"\n📸 Testing: {os.path.basename(img_path)}")
    
    try:
        with open(img_path, 'rb') as f:
            r = requests.post('http://localhost:5000/api/ai/analyze', files={'image': f})
        
        if r.status_code == 200:
            data = r.json()
            risk = data.get('risk_level', 'Unknown')
            score = data.get('risk_score', 0)
            classification = data.get('classification', 'Unknown')
            detection = data.get('detection')
            
            risk_icon = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(risk, "⚪")
            
            print(f"   {risk_icon} Risk: {risk} ({score}%)")
            print(f"   Classification: {classification}")
            print(f"   Detection Method: {detection.get('label') if detection else 'None'}")
            print(f"   Stages: {len(data.get('pipeline_stages', []))}/6")
        else:
            print(f"   ❌ Failed: {r.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {e}")

print("\n" + "=" * 70 + "\n")

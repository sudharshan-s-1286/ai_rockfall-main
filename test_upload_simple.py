
import requests

import os
# Test image upload with the generated crack image
test_image = os.path.abspath("outputs/generated_medium_risk.png")

print("Testing Image Upload Detection...")
print(f"Image: {test_image}")

with open(test_image, 'rb') as f:
    files = {'image': f}
    r = requests.post('http://localhost:5000/api/ai/analyze', files=files)

print(f"\nStatus Code: {r.status_code}")

data = r.json()

if 'error' in data:
    print(f"❌ Error: {data['error']}")
else:
    print(f"✅ Success!")
    print(f"   Risk Level: {data.get('risk_level')}")
    print(f"   Risk Score: {data.get('risk_score')}%")
    print(f"   Detection: {bool(data.get('detection'))}")
    print(f"   Classification: {data.get('classification')}")
    print(f"   Pipeline Stages: {len(data.get('pipeline_stages', []))}/6")
    print(f"   Has Image B64: {bool(data.get('image_b64'))}")
    
    print(f"\nPipeline Stages:")
    for stage in data.get('pipeline_stages', []):
        print(f"   • {stage}")

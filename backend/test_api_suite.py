import os
import sys
import json
import urllib.request

def post_multipart(url, filepath):
    boundary = '----WebKitFormBoundaryTestSuite789'
    filename = os.path.basename(filepath)
    with open(filepath, 'rb') as f:
        file_bytes = f.read()
    
    body = bytearray()
    body.extend(f'--{boundary}\r\n'.encode('utf-8'))
    body.extend(f'Content-Disposition: form-data; name="image"; filename="{filename}"\r\n'.encode('utf-8'))
    body.extend(b'Content-Type: image/png\r\n\r\n')
    body.extend(file_bytes)
    body.extend(f'\r\n--{boundary}--\r\n'.encode('utf-8'))
    
    req = urllib.request.Request(url, data=body)
    req.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode('utf-8'))

def run_tests():
    test_dir = 'dataset/community_test'
    if not os.path.exists(test_dir):
        print(f"Directory {test_dir} does not exist.")
        return

    ai_files = [os.path.join(test_dir, 'ai_generated', f) for f in os.listdir(os.path.join(test_dir, 'ai_generated'))[:5]]
    real_files = [os.path.join(test_dir, 'real', f) for f in os.listdir(os.path.join(test_dir, 'real'))[:5]]

    print("=== LIVE API TEST: AI GENERATED IMAGES ===")
    for img in ai_files:
        res = post_multipart('http://127.0.0.1:5000/api/predict', img)
        data = res.get('data') if isinstance(res.get('data'), dict) else res
        pred = data.get('prediction')
        conf = data.get('confidence_score')
        lvl = data.get('confidence_level') or data.get('verification_status')
        print(f"File: {os.path.basename(img)} -> Pred: {pred} ({conf}%) Level: {lvl}")
        assert pred == 'AI_GENERATED', f"Expected AI_GENERATED for {img} but got {pred}"

    print("\n=== LIVE API TEST: REAL PHOTOGRAPHIC IMAGES ===")
    for img in real_files:
        res = post_multipart('http://127.0.0.1:5000/api/predict', img)
        data = res.get('data') if isinstance(res.get('data'), dict) else res
        pred = data.get('prediction')
        conf = data.get('confidence_score')
        lvl = data.get('confidence_level') or data.get('verification_status')
        print(f"File: {os.path.basename(img)} -> Pred: {pred} ({conf}%) Level: {lvl}")
        assert pred == 'REAL', f"Expected REAL for {img} but got {pred}"

    print("\nAll live API tests passed with 100% accuracy!")

if __name__ == '__main__':
    run_tests()

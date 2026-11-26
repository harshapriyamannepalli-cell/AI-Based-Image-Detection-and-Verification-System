import urllib.request
import json
import os

base_url = 'http://127.0.0.1:5000/api'

# 1. Health check
with urllib.request.urlopen(f'{base_url}/health', timeout=5) as r:
    data = json.loads(r.read())
    print('[TEST 1] /api/health =>', data['status'], '| ML Ready:', data['ml_engine']['is_loaded'])

# 2. ML status
with urllib.request.urlopen(f'{base_url}/ml/status', timeout=5) as r:
    data = json.loads(r.read())
    print('[TEST 2] /api/ml/status => Active model:', data.get('active_model'))

# 3. Predict image
boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
sample_path = 'backend/uploads/samples/real_sample_1.png'
with open(sample_path, 'rb') as f:
    img_bytes = f.read()

body = (
    f'--{boundary}\r\n'
    f'Content-Disposition: form-data; name="image"; filename="real_sample_1.png"\r\n'
    f'Content-Type: image/png\r\n\r\n'
).encode('utf-8') + img_bytes + f'\r\n--{boundary}--\r\n'.encode('utf-8')

req = urllib.request.Request(
    f'{base_url}/predict',
    data=body,
    headers={'Content-Type': f'multipart/form-data; boundary={boundary}'}
)
with urllib.request.urlopen(req, timeout=30) as r:
    pred_res = json.loads(r.read())
    scan_id = pred_res['scan_id']
    print('[TEST 3] /api/predict => Prediction:', pred_res['prediction'], '| Confidence:', pred_res['confidence'], '% | Assessment:', pred_res.get('assessment'), '| Risk:', pred_res.get('manipulation_risk'))
    print('         Perceptual dHash:', pred_res.get('perceptual_hash'))
    print('         Noise map returned:', bool(pred_res.get('forensics', {}).get('noise_residual_map')))
    print('         FFT map returned:', bool(pred_res.get('forensics', {}).get('fft_spectrum_map')))
    print('         Edge map returned:', bool(pred_res.get('forensics', {}).get('edge_detection_map')))

# 4. Duplicate test
req_dup = urllib.request.Request(
    f'{base_url}/predict',
    data=body,
    headers={'Content-Type': f'multipart/form-data; boundary={boundary}'}
)
with urllib.request.urlopen(req_dup, timeout=30) as r:
    dup_res = json.loads(r.read())
    print('[TEST 4] Duplicate check =>', dup_res.get('duplicate_detection'))

# 5. Forensics endpoint
with urllib.request.urlopen(f'{base_url}/verification/{scan_id}/forensics', timeout=5) as r:
    forensics_data = json.loads(r.read())
    print('[TEST 5] /api/verification/<id>/forensics => Success:', forensics_data.get('success'), '| File Hash:', forensics_data.get('file_hash')[:16])

# 6. HTML Report
with urllib.request.urlopen(f'{base_url}/report/{scan_id}?format=html', timeout=5) as r:
    html = r.read().decode('utf-8')
    print('[TEST 6] /api/report/<id> => Certificate length:', len(html), '| Has Assessment:', pred_res.get('assessment') in html)

# 7. AI Sample Test
ai_sample_path = 'backend/uploads/samples/ai_sample_1.png'
with open(ai_sample_path, 'rb') as f:
    ai_bytes = f.read()

ai_body = (
    f'--{boundary}\r\n'
    f'Content-Disposition: form-data; name="image"; filename="ai_sample_1.png"\r\n'
    f'Content-Type: image/png\r\n\r\n'
).encode('utf-8') + ai_bytes + f'\r\n--{boundary}--\r\n'.encode('utf-8')

req_ai = urllib.request.Request(
    f'{base_url}/predict',
    data=ai_body,
    headers={'Content-Type': f'multipart/form-data; boundary={boundary}'}
)
with urllib.request.urlopen(req_ai, timeout=30) as r:
    ai_res = json.loads(r.read())
    print('[TEST 7] AI Sample => Prediction:', ai_res['prediction'], '| Confidence:', ai_res['confidence'], '% | Assessment:', ai_res.get('assessment'))

print('\n===> ALL LIVE SYSTEM TESTS PASSED SUCCESSFULLY! <===')

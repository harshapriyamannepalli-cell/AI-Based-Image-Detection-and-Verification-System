import os
import sys
sys.path.insert(0, 'backend')
from ml.predictor import ImagePredictor

p = ImagePredictor()
test_dir = 'dataset/community_test/real'
print("=== REAL SAMPLES DIAGNOSIS ===")
for f in os.listdir(test_dir)[:8]:
    path = os.path.join(test_dir, f)
    res = p.predict(path)
    sig = res['forensics']['signal_metrics']
    meta = res['forensics']['metadata_status']
    print(f"File: {f}")
    print(f"  CNN prob: {res['cnn_raw_probability']}, Final AI prob: {res['raw_probability']}, Pred: {res['prediction']} ({res['confidence_score']}%)")
    print(f"  Kurtosis: {sig.get('residual_kurtosis')}, Disp: {sig.get('patch_dispersion')}, NoiseVar: {sig.get('sensor_noise_variance')}, HF: {sig.get('high_frequency_energy')}")
    print(f"  Camera: {meta.get('camera_info_status')}, Software: {meta.get('editing_software_status')}")
    print("-" * 50)

test_ai_dir = 'dataset/community_test/ai_generated'
print("\n=== AI SAMPLES DIAGNOSIS ===")
for f in os.listdir(test_ai_dir)[:8]:
    path = os.path.join(test_ai_dir, f)
    res = p.predict(path)
    sig = res['forensics']['signal_metrics']
    meta = res['forensics']['metadata_status']
    print(f"File: {f}")
    print(f"  CNN prob: {res['cnn_raw_probability']}, Final AI prob: {res['raw_probability']}, Pred: {res['prediction']} ({res['confidence_score']}%)")
    print(f"  Kurtosis: {sig.get('residual_kurtosis')}, Disp: {sig.get('patch_dispersion')}, NoiseVar: {sig.get('sensor_noise_variance')}, HF: {sig.get('high_frequency_energy')}")
    print("-" * 50)

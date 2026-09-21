import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image, ImageFilter
from ml.model_loader import ModelLoader
from ml.preprocessor import ImagePreprocessor
from scratch.test_calibrated_fusion import compute_calibrated_ai_probability

preprocessor = ImagePreprocessor((224, 224))
model_loader = ModelLoader()
model = model_loader.load_model()

def extract_forensics(image_path):
    with Image.open(image_path) as img:
        rgb = img.convert("RGB")
        w, h = rgb.size
        gray = rgb.convert("L")
        blurred = gray.filter(ImageFilter.GaussianBlur(radius=1.2))
        g_arr = np.array(gray, dtype=np.float32)
        b_arr = np.array(blurred, dtype=np.float32)
        residual = g_arr - b_arr
        res_std = float(np.std(residual))
        res_kurtosis = float(np.mean((residual - np.mean(residual))**4) / (res_std**4 + 1e-6)) if res_std > 0 else 0.0

        hsv = rgb.convert("HSV")
        _, s, v = hsv.split()
        s_arr = np.array(s, dtype=np.float32)
        v_arr = np.array(v, dtype=np.float32)
        sat_mean = float(np.mean(s_arr))
        sat_std = float(np.std(s_arr))
        val_contrast = float(np.std(v_arr))

        p_size = 32
        hp, wp = h // p_size, w // p_size
        patch_vars = []
        if hp > 1 and wp > 1:
            for i in range(min(hp, 6)):
                for j in range(min(wp, 6)):
                    p = g_arr[i*p_size:(i+1)*p_size, j*p_size:(j+1)*p_size]
                    patch_vars.append(float(np.var(p)))
            dispersion = float(np.std(patch_vars)) if patch_vars else 0.0
        else:
            dispersion = 0.0

        f_transform = np.fft.fft2(g_arr[:224, :224] if w >= 224 and h >= 224 else g_arr)
        f_shift = np.fft.fftshift(f_transform)
        magnitude_spectrum = np.abs(f_shift)
        cy, cx = magnitude_spectrum.shape[0] // 2, magnitude_spectrum.shape[1] // 2
        high_freq_mask = np.ones_like(magnitude_spectrum)
        r = min(cx, cy) // 3
        y_idx, x_idx = np.ogrid[:magnitude_spectrum.shape[0], :magnitude_spectrum.shape[1]]
        center_mask = ((y_idx - cy)**2 + (x_idx - cx)**2) <= r**2
        high_freq_mask[center_mask] = 0
        hf_energy = float(np.sum(magnitude_spectrum * high_freq_mask)) / (float(np.sum(magnitude_spectrum)) + 1e-6)

        return {
            "res_std": res_std,
            "res_kurtosis": res_kurtosis,
            "sat_mean": sat_mean,
            "sat_std": sat_std,
            "val_contrast": val_contrast,
            "dispersion": dispersion,
            "hf_energy": hf_energy
        }

def test_single(image_path):
    batch, _ = preprocessor.load_and_preprocess(image_path)
    cnn_raw = float(model.predict(batch, verbose=0)[0][0])
    f = extract_forensics(image_path)
    prob = compute_calibrated_ai_probability(cnn_raw, f)
    is_ai = prob >= 0.50
    pred = "AI_GENERATED" if is_ai else "REAL"
    conf = round((prob if is_ai else (1.0 - prob)) * 100.0, 2)
    return pred, conf, prob

# 1. Test User Cybernetic Sample
user_sample = BASE_DIR / "scratch" / "user_cyber_ai_sample.png"
pred, conf, prob = test_single(str(user_sample))
print(f"\n[USER CYBERNETIC AI SAMPLE] -> Prediction: {pred} | Confidence: {conf}% | AI Prob: {prob:.4f}")

# 2. Test Realistic Diffusion Sample
diff_sample = BASE_DIR / "scratch" / "realistic_diffusion_test.png"
pred, conf, prob = test_single(str(diff_sample))
print(f"[REALISTIC DIFFUSION SAMPLE] -> Prediction: {pred} | Confidence: {conf}% | AI Prob: {prob:.4f}")

# 3. Test Real Test Samples
print("\n--- 5 Real Test Samples ---")
test_real_dir = BASE_DIR.parent / "dataset" / "test" / "REAL"
for p in list(test_real_dir.glob("*.png"))[:5]:
    pred, conf, prob = test_single(str(p))
    print(f"  {p.name} -> {pred:<12} (Conf: {conf}%, Prob: {prob:.4f})")

# 4. Test AI Test Samples
print("\n--- 5 AI Test Samples ---")
test_ai_dir = BASE_DIR.parent / "dataset" / "test" / "AI_GENERATED"
for p in list(test_ai_dir.glob("*.png"))[:5]:
    pred, conf, prob = test_single(str(p))
    print(f"  {p.name} -> {pred:<12} (Conf: {conf}%, Prob: {prob:.4f})")

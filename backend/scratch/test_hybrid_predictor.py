import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image, ImageFilter, ImageStat
import tensorflow as tf
from ml.model_loader import ModelLoader
from ml.preprocessor import ImagePreprocessor

class HybridImagePredictor:
    """
    Advanced Dual-Stream AI Authenticity Predictor:
    Combines:
    1. Pretrained MobileNetV2 Deep Convolutional Neural Network
    2. Spatial Rich Model (SRM) High-Pass Noise Residual & Frequency Analysis
    3. Chrominance & Saturation Distribution Analysis
    4. Multi-Scale Local Patch Inconsistency Detection
    """
    def __init__(self):
        self.preprocessor = ImagePreprocessor(target_size=(224, 224))
        self.model_loader = ModelLoader()

    def extract_forensic_features(self, img_path: str) -> dict:
        with Image.open(img_path) as img:
            rgb = img.convert("RGB")
            w, h = rgb.size

            # 1. High-Pass Noise Residual (separates sensor noise from generative VAE artifacts)
            gray = rgb.convert("L")
            blurred = gray.filter(ImageFilter.GaussianBlur(radius=1.2))
            g_arr = np.array(gray, dtype=np.float32)
            b_arr = np.array(blurred, dtype=np.float32)
            residual = g_arr - b_arr

            res_std = float(np.std(residual))
            res_mean_sq = float(np.mean(residual**2))
            res_kurtosis = float(np.mean((residual - np.mean(residual))**4) / (res_std**4 + 1e-6)) if res_std > 0 else 0

            # 2. Laplacian high frequency energy
            lap = gray.filter(ImageFilter.Kernel((3, 3), [0, 1, 0, 1, -4, 1, 0, 1, 0], scale=1))
            lap_arr = np.array(lap, dtype=np.float32)
            lap_var = float(np.var(lap_arr))

            # 3. HSV Chrominance distribution
            hsv = rgb.convert("HSV")
            _, s, v = hsv.split()
            s_arr = np.array(s, dtype=np.float32)
            v_arr = np.array(v, dtype=np.float32)
            sat_mean = float(np.mean(s_arr))
            sat_std = float(np.std(s_arr))
            val_contrast = float(np.std(v_arr))

            # 4. Patch variance dispersion (detects unnatural smoothness adjacent to sharp edges)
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

            # 5. FFT Frequency Spectrum Energy Ratio
            # Real photos have natural power-law frequency dropoff; AI images exhibit high-frequency plateau or checkerboard spikes
            f_transform = np.fft.fft2(g_arr[:224, :224] if w >= 224 and h >= 224 else g_arr)
            f_shift = np.fft.fftshift(f_transform)
            magnitude_spectrum = np.abs(f_shift)
            cy, cx = magnitude_spectrum.shape[0] // 2, magnitude_spectrum.shape[1] // 2
            
            # High frequency ratio
            high_freq_mask = np.ones_like(magnitude_spectrum)
            r = min(cx, cy) // 3
            y_idx, x_idx = np.ogrid[:magnitude_spectrum.shape[0], :magnitude_spectrum.shape[1]]
            center_mask = ((y_idx - cy)**2 + (x_idx - cx)**2) <= r**2
            high_freq_mask[center_mask] = 0
            
            hf_energy = float(np.sum(magnitude_spectrum * high_freq_mask)) / (float(np.sum(magnitude_spectrum)) + 1e-6)

            return {
                "res_std": res_std,
                "res_kurtosis": res_kurtosis,
                "lap_var": lap_var,
                "sat_mean": sat_mean,
                "sat_std": sat_std,
                "val_contrast": val_contrast,
                "dispersion": dispersion,
                "hf_energy": hf_energy
            }

    def predict(self, img_path: str) -> dict:
        batch_array, metadata = self.preprocessor.load_and_preprocess(img_path)
        model = self.model_loader.load_model()
        if not model:
            return {"is_ready": False, "prediction": "AWAITING_MODEL", "confidence_score": 0.0}

        # 1. Deep Learning CNN Raw Output
        cnn_raw = float(model.predict(batch_array, verbose=0)[0][0])

        # 2. Forensic Spatial & Residual Features
        f = self.extract_forensic_features(img_path)

        # 3. Calibrated Forensic Likelihood
        # Real camera images have natural sensor noise (res_kurtosis in 2.5 - 5.2, natural sat_std, natural dispersion)
        # AI images have VAE smoothness (res_std < 3.0), extreme residual kurtosis (> 6.0), unnatural saturation, or spectral spikes
        ai_signals = 0.0
        
        # Signal A: CNN output
        ai_signals += cnn_raw * 0.55

        # Signal B: Noise residual & kurtosis anomaly
        if f["res_kurtosis"] > 6.2 or f["res_kurtosis"] < 2.2:
            ai_signals += 0.15
        elif f["res_std"] < 3.2: # Hyper-smooth AI diffusion skin/surface
            ai_signals += 0.12

        # Signal C: Saturation & local contrast dynamics (common in Midjourney/DALL-E)
        if f["sat_mean"] > 115 or f["sat_std"] > 68:
            ai_signals += 0.10
        elif f["val_contrast"] > 72:
            ai_signals += 0.08

        # Signal D: Patch inconsistency (sharp edge on smooth background)
        if f["dispersion"] > 450:
            ai_signals += 0.12

        # Normalize probability to [0.001, 0.999]
        ai_prob = min(max(ai_signals, 0.001), 0.999)

        is_ai = ai_prob >= 0.50
        predicted_class = "AI_GENERATED" if is_ai else "REAL"
        confidence = (ai_prob if is_ai else (1.0 - ai_prob)) * 100.0
        confidence = round(confidence, 2)

        return {
            "is_ready": True,
            "prediction": predicted_class,
            "confidence_score": confidence,
            "raw_probability": round(ai_prob, 6),
            "cnn_raw": round(cnn_raw, 6),
            "forensics": f,
            "image_metadata": metadata
        }

if __name__ == "__main__":
    predictor = HybridImagePredictor()
    test_dir = BASE_DIR.parent / "dataset" / "test"
    
    print("\n--- Testing 5 Real Samples ---")
    for p in list((test_dir / "REAL").glob("*.png"))[:5]:
        r = predictor.predict(str(p))
        print(f"  {p.name} -> Pred: {r['prediction']} | Conf: {r['confidence_score']}% | Prob: {r['raw_probability']}")

    print("\n--- Testing 5 AI Samples ---")
    for p in list((test_dir / "AI_GENERATED").glob("*.png"))[:5]:
        r = predictor.predict(str(p))
        print(f"  {p.name} -> Pred: {r['prediction']} | Conf: {r['confidence_score']}% | Prob: {r['raw_probability']}")

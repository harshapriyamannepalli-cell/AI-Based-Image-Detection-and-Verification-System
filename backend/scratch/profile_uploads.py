import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image, ImageFilter
import sqlite3

def compute_forensic_metrics(img: Image.Image) -> dict:
    rgb = img.convert("RGB")
    w, h = rgb.size
    gray = rgb.convert("L")
    g_arr = np.array(gray, dtype=np.float32)

    # 1. High-Pass Noise Residual (SRM / Gaussian subtraction)
    blurred = gray.filter(ImageFilter.GaussianBlur(radius=1.0))
    b_arr = np.array(blurred, dtype=np.float32)
    residual = g_arr - b_arr

    res_std = float(np.std(residual))
    res_kurt = float(np.mean((residual - np.mean(residual))**4) / (res_std**4 + 1e-6)) if res_std > 0 else 0.0

    # 2. 2D FFT Frequency Spectrum Analysis (checks for VAE 8x8 latent grid & GAN checkerboard)
    crop_size = min(w, h, 512)
    crop_gray = g_arr[:crop_size, :crop_size]
    f = np.fft.fft2(crop_gray)
    fshift = np.fft.fftshift(f)
    mag = np.abs(fshift)
    mag_log = np.log(mag + 1.0)

    # High-frequency to Low-frequency ratio
    cy, cx = mag.shape[0] // 2, mag.shape[1] // 2
    r_inner = min(cx, cy) // 4
    r_outer = min(cx, cy) // 2
    y_idx, x_idx = np.ogrid[:mag.shape[0], :mag.shape[1]]
    dist_from_center = np.sqrt((y_idx - cy)**2 + (x_idx - cx)**2)

    low_freq_energy = np.sum(mag[dist_from_center <= r_inner])
    high_freq_energy = np.sum(mag[(dist_from_center > r_inner) & (dist_from_center <= r_outer)])
    hf_ratio = float(high_freq_energy / (low_freq_energy + 1e-6))

    # 3. Local Laplacian Variance (edge crispness vs synthetic blur)
    lap = gray.filter(ImageFilter.Kernel((3, 3), [0, 1, 0, 1, -4, 1, 0, 1, 0], scale=1))
    lap_arr = np.array(lap, dtype=np.float32)
    lap_var = float(np.var(lap_arr))

    # 4. Color channel correlation (R-G, G-B cross correlation)
    r, g, b = rgb.split()
    r_arr, g_arr_c, b_arr = np.array(r, dtype=np.float32), np.array(g, dtype=np.float32), np.array(b, dtype=np.float32)
    rg_corr = float(np.corrcoef(r_arr.flatten(), g_arr_c.flatten())[0, 1]) if np.std(r_arr) > 0 and np.std(g_arr_c) > 0 else 1.0

    return {
        "size": f"{w}x{h}",
        "res_std": round(res_std, 2),
        "res_kurt": round(res_kurt, 2),
        "hf_ratio": round(hf_ratio, 4),
        "lap_var": round(lap_var, 2),
        "rg_corr": round(rg_corr, 4)
    }

# Inspect all uploads
uploads_dir = BASE_DIR / "uploads"
db_path = BASE_DIR / "database" / "detector.db"
conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()
cursor.execute("SELECT id, original_filename, filename, prediction FROM scans ORDER BY id DESC LIMIT 15")
rows = cursor.fetchall()
conn.close()

print("=" * 80)
print(f"{'ID':<4} | {'Original Filename':<35} | {'Size':<10} | {'ResKurt':<8} | {'ResStd':<8} | {'HFRatio':<8} | {'LapVar':<8}")
print("=" * 80)

for r in rows:
    f_path = uploads_dir / r[2]
    if f_path.exists():
        with Image.open(f_path) as im:
            m = compute_forensic_metrics(im)
            print(f"#{r[0]:<3} | {r[1]:<35} | {m['size']:<10} | {m['res_kurt']:<8} | {m['res_std']:<8} | {m['hf_ratio']:<8} | {m['lap_var']:<8}")

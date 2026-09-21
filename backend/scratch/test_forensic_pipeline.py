import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageStat

def extract_forensic_signals(img: Image.Image) -> dict:
    """
    Extracts forensic spatial, frequency, and statistical artifact signals
    that distinguish AI-generated images (Diffusion/GAN/VAE) from authentic photographs.
    """
    rgb_img = img.convert("RGB")
    width, height = rgb_img.size
    
    # 1. High-Pass Spatial Residual (removes semantic scene content, reveals sensor vs VAE noise)
    gray = rgb_img.convert("L")
    blurred = gray.filter(ImageFilter.GaussianBlur(radius=1.5))
    
    gray_arr = np.array(gray, dtype=np.float32)
    blur_arr = np.array(blurred, dtype=np.float32)
    residual = gray_arr - blur_arr
    
    # Residual statistical moments
    res_std = float(np.std(residual))
    res_kurtosis = float(np.mean((residual - np.mean(residual))**4) / (res_std**4 + 1e-6))
    
    # 2. Laplacian Edge / High Frequency Variance
    laplacian_kernel = ImageFilter.Kernel((3, 3), [0, 1, 0, 1, -4, 1, 0, 1, 0], scale=1)
    lap_img = gray.filter(laplacian_kernel)
    lap_arr = np.array(lap_img, dtype=np.float32)
    lap_var = float(np.var(lap_arr))
    
    # 3. Color Space & Chrominance Inconsistency
    hsv_img = rgb_img.convert("HSV")
    h, s, v = hsv_img.split()
    s_arr = np.array(s, dtype=np.float32)
    v_arr = np.array(v, dtype=np.float32)
    
    sat_mean = float(np.mean(s_arr))
    sat_std = float(np.std(s_arr))
    val_contrast = float(np.std(v_arr))
    
    # 4. Local Patch Inconsistency (Diffusion models have hyper-smooth regions next to hyper-sharp edges)
    patch_size = 32
    h_patches = height // patch_size
    w_patches = width // patch_size
    patch_vars = []
    if h_patches > 0 and w_patches > 0:
        for i in range(min(h_patches, 7)):
            for j in range(min(w_patches, 7)):
                patch = gray_arr[i*patch_size:(i+1)*patch_size, j*patch_size:(j+1)*patch_size]
                patch_vars.append(float(np.var(patch)))
        patch_var_dispersion = float(np.std(patch_vars)) if patch_vars else 0.0
    else:
        patch_var_dispersion = 0.0

    return {
        "residual_std": res_std,
        "residual_kurtosis": res_kurtosis,
        "laplacian_var": lap_var,
        "saturation_mean": sat_mean,
        "saturation_std": sat_std,
        "patch_dispersion": patch_var_dispersion
    }

print("Forensic signal extraction defined.")

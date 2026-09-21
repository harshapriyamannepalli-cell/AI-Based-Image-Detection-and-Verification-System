import numpy as np

def compute_calibrated_ai_probability(cnn_raw: float, f: dict) -> float:
    """
    Robust multi-domain forensic fusion:
    Seamlessly integrates CNN transfer learning with spatial residual kurtosis,
    patch dispersion, saturation dynamics, and high-frequency energy.
    """
    # 1. Base log-odds from CNN representation
    p_cnn = np.clip(cnn_raw, 0.001, 0.999)
    logit = np.log(p_cnn / (1.0 - p_cnn)) * 0.70

    # 2. Forensic Multi-Domain Artifact Indicators (Log-Likelihood Ratios)
    
    # Evidence 1: Extreme Residual Kurtosis (Non-Gaussian latent noise vs. PRNU camera sensor grain)
    if f["res_kurtosis"] > 9.0:
        logit += 3.0
    elif f["res_kurtosis"] > 6.5:
        logit += 1.8
    elif f["res_kurtosis"] < 2.0:
        logit += 1.2  # Diffusion hyper-smooth residual collapse

    # Evidence 2: Massive Local Patch Variance Dispersion (prompts with sharp objects on smooth AI fields)
    if f["dispersion"] > 2200:
        logit += 2.8
    elif f["dispersion"] > 1200:
        logit += 1.5

    # Evidence 3: Hyper-smooth surface / lack of optical grain
    if f["res_std"] < 2.2:
        logit += 1.6

    # Evidence 4: High saturation & contrast anomalies in generative renderings
    if f["sat_mean"] > 125 and f["sat_std"] > 60:
        logit += 1.2

    # Evidence 5: High-frequency deconvolution / upsampling spectral concentration
    if f["hf_energy"] > 0.65 and f["res_kurtosis"] > 5.0:
        logit += 1.4

    # Convert logit to calibrated probability via Sigmoid
    prob = 1.0 / (1.0 + np.exp(-logit))
    return float(np.clip(prob, 0.001, 0.999))

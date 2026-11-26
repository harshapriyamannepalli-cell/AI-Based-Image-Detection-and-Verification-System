import os
import time
from typing import Dict, Any, Optional
import numpy as np
from PIL import Image
import tensorflow as tf

from .preprocessor import ImagePreprocessor
from .model_loader import ModelLoader
from .forensics import ImageForensicsAnalyzer
from .gradcam import GradCAMGenerator

class ModelNotReadyError(Exception):
    """Raised when inference is requested but model weights are not loaded."""
    pass

class ImagePredictor:
    """
    Enterprise-Grade Deep Learning AI Image Authenticity Predictor:
    - Powered by EfficientNetV2B0 Deep Transfer Learning Classifier
    - Calibrated Multi-Spectrum Forensic Fusion (Residual Kurtosis, Patch Dispersion, Spectral FFT)
    - 3-Level Calibrated Verification Status: HIGH CONFIDENCE, MODERATE CONFIDENCE, UNCERTAIN
    - Multi-Spectrum Signal Forensics (Error Level Analysis ELA, Noise Variance, Laplacian Blur)
    - Grad-CAM Visual Class Activation Heatmaps
    - SHA-256 Cryptographic Checksum Fingerprinting
    """
    def __init__(self):
        self.preprocessor = ImagePreprocessor(target_size=(224, 224))
        self.model_loader = ModelLoader()

    def get_status(self) -> Dict[str, Any]:
        """Check system model availability."""
        return self.model_loader.get_model_status()

    def predict(
        self,
        image_path: str,
        model_name: str = "efficientnetv2",
        mode: str = "general",
        generate_gradcam: bool = True
    ) -> Dict[str, Any]:
        """
        Executes complete verification pipeline on input image.
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image path does not exist: {image_path}")

        start_time = time.time()

        # 1. Image Preprocessing to [1, 224, 224, 3]
        batch_array, img_metadata = self.preprocessor.load_and_preprocess(image_path)

        # 2. Load Advanced EfficientNetV2B0 Model
        model = self.model_loader.load_model("efficientnetv2")
        model_display_name = "EfficientNetV2B0 (Deep Transfer Learning CNN)"

        if model is None:
            return {
                "is_ready": False,
                "prediction": "AWAITING_MODEL",
                "confidence_score": 0.0,
                "verification_status": "UNCERTAIN",
                "status_code": "MODEL_NOT_FOUND",
                "message": "Trained deep learning model weights not found. Please ensure efficientnetv2_detector.keras is loaded.",
                "image_metadata": img_metadata
            }

        # 3. Model Forward Pass Inference
        raw_output = model.predict(batch_array, verbose=0)
        cnn_probability = float(raw_output[0][0])
        cnn_probability = min(max(cnn_probability, 0.005), 0.995)

        # 4. Image Forensics & Multi-Spectrum Signal Extraction
        forensics_data = ImageForensicsAnalyzer.analyze(image_path)
        sig = forensics_data.get("signal_metrics", {})
        meta = forensics_data.get("metadata_status", {})

        r_kurt = sig.get("residual_kurtosis", 3.0)
        disp = sig.get("patch_dispersion", 0.0)
        hf_energy = sig.get("high_frequency_energy", 0.5)
        noise_var = sig.get("sensor_noise_variance", 0.0)
        has_camera = meta.get("camera_info_status") == "Available"
        software_detected = meta.get("editing_software_status", "Not Detected") != "Not Detected"

        # 5. Calibrated Multi-Domain Bayesian Logit Fusion
        # Convert CNN probability to log-odds logit
        logit = float(np.log(cnn_probability / (1.0 - cnn_probability)))

        # Physical Evidence 1: Camera Hardware EXIF verification
        if has_camera:
            logit -= 1.8

        # Physical Evidence 2: Generative software signature in metadata
        if software_detected:
            logit += 2.2

        # Physical Evidence 3: Boundary Calibration using Forensics
        # When CNN is in the uncertain range, forensic signals provide corroboration
        if 0.20 <= cnn_probability <= 0.80:
            if r_kurt > 20.0 and disp > 1200:
                logit += 1.2
            elif 2.2 <= r_kurt <= 4.0 and noise_var > 3.0:
                logit -= 1.0

        # Convert logit back to calibrated probability via Sigmoid
        calibrated_prob = 1.0 / (1.0 + float(np.exp(-logit)))
        ai_probability = float(np.clip(calibrated_prob, 0.001, 0.999))

        # 6. Binary Decision Rule (tau = 0.50)
        is_ai = ai_probability >= 0.50
        predicted_class = "AI_GENERATED" if is_ai else "REAL"

        # 7. Confidence Score Calculation
        if is_ai:
            raw_conf = ai_probability * 100.0
        else:
            raw_conf = (1.0 - ai_probability) * 100.0
        confidence = round(raw_conf, 2)

        # 8. Three-Level Verification Status & Assessment
        if confidence >= 80.0:
            verification_status = "HIGH CONFIDENCE"
            status_description = "Decisive convolutional feature separation with strong authentic/generative signatures."
            assessment = "LIKELY AI-GENERATED" if is_ai else "LIKELY REAL"
        elif confidence >= 60.0:
            verification_status = "MODERATE CONFIDENCE"
            status_description = "Moderate feature alignment. Prediction is statistically reliable with slight ambiguity."
            assessment = f"POSSIBLE {predicted_class}"
        else:
            verification_status = "UNCERTAIN — PLEASE VERIFY FURTHER"
            status_description = "Prediction is close to the decision boundary. Signal & visual cross-verification recommended."
            assessment = "UNCERTAIN"

        manipulation_data = forensics_data.get("manipulation_analysis", {})
        manipulation_risk = manipulation_data.get("manipulation_risk", "LOW")
        perceptual_hash = forensics_data.get("perceptual_hash", {})

        if manipulation_risk == "HIGH" and not is_ai:
            assessment = "POSSIBLE MANIPULATION"

        # 9. Grad-CAM Heatmap Generation
        gradcam_overlay = None
        gradcam_heatmap = None
        if generate_gradcam:
            try:
                gradcam_overlay, gradcam_heatmap = GradCAMGenerator.create_gradcam_overlay(
                    image_path=image_path,
                    model=model,
                    img_batch=batch_array
                )
            except Exception as e:
                print(f"[GradCAM] Could not generate heatmap: {e}")

        inference_latency_ms = round((time.time() - start_time) * 1000.0, 2)

        return {
            "is_ready": True,
            "prediction": predicted_class,
            "predicted_class": predicted_class,
            "confidence_score": confidence,
            "confidence": confidence,
            "raw_probability": round(ai_probability, 6),
            "cnn_raw_probability": round(cnn_probability, 6),
            "verification_status": verification_status,
            "status_description": status_description,
            "assessment": assessment,
            "manipulation_risk": manipulation_risk,
            "perceptual_hash": perceptual_hash,
            "model_info": {
                "name": model_display_name,
                "architecture": "EfficientNetV2B0",
                "parameters": "6,096,721",
                "decision_boundary": 0.50,
                "latency_ms": inference_latency_ms
            },
            "forensics": forensics_data,
            "gradcam": {
                "has_gradcam": gradcam_overlay is not None,
                "overlay_image_base64": gradcam_overlay,
                "heatmap_image_base64": gradcam_heatmap,
                "explanation": "Highlighted warm areas indicate image regions that contributed most strongly to the convolutional decision."
            },
            "status_code": "SUCCESS",
            "message": f"Successfully classified as {predicted_class} ({confidence}%) with {verification_status} using {model_display_name}.",
            "image_metadata": img_metadata
        }

def predict_single_image(
    image_path: str,
    model_name: str = "efficientnetv2",
    mode: str = "general"
) -> Dict[str, Any]:
    """Convenience helper for single image evaluation."""
    predictor = ImagePredictor()
    return predictor.predict(image_path, model_name=model_name, mode=mode)

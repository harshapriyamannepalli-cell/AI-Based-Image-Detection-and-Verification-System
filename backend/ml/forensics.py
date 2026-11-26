import os
import io
import cv2
import hashlib
import base64
import numpy as np
from PIL import Image, ImageChops, ImageEnhance, ExifTags
from typing import Dict, Any, Optional, Tuple

class ImageForensicsAnalyzer:
    """
    Enterprise-Grade Digital Signal & Forensic Analysis Engine:
    - Computes SHA-256 cryptographic hash for tamper-evident auditing
    - Performs Error Level Analysis (ELA) to detect compression rate disparities
    - Extracts EXIF metadata headers (Camera Make, Model, ISO, Shutter, Lens, Software)
    - Measures spatial Laplacian blur / edge sharpness variance
    - Measures high-pass residual kurtosis (diffusion noise anomaly vs PRNU camera grain)
    - Measures local patch variance dispersion and FFT spectral deconvolution energy
    - Computes 4-Factor Authenticity Risk Radar Breakdown
    """

    @staticmethod
    def compute_sha256(image_path: str) -> str:
        """Computes SHA-256 checksum of the image file."""
        sha256 = hashlib.sha256()
        with open(image_path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                sha256.update(chunk)
        return sha256.hexdigest()

    @staticmethod
    def generate_ela_map(image_path: str, quality: int = 90, scale: int = 15) -> Tuple[str, float]:
        """
        Generates Error Level Analysis (ELA) image and computes mean ELA discrepancy score.
        ELA highlights areas of different compression levels across the image matrix.
        """
        try:
            original = Image.open(image_path).convert("RGB")
            
            # Save temporary copy at fixed JPEG compression rate
            buffer = io.BytesIO()
            original.save(buffer, "JPEG", quality=quality)
            buffer.seek(0)
            resaved = Image.open(buffer)

            # Compute pixel difference
            ela_image = ImageChops.difference(original, resaved)
            
            # Measure mean difference
            ela_arr = np.array(ela_image, dtype=np.float32)
            ela_mean_diff = float(np.mean(ela_arr))

            # Extrapolate visual brightness for inspection
            extrema = ela_image.getextrema()
            max_diff = max([ex[1] for ex in extrema]) if extrema else 1
            if max_diff == 0:
                max_diff = 1
            scale_factor = min(int(255.0 / max_diff), scale)
            
            enhanced_ela = ImageEnhance.Brightness(ela_image).enhance(scale_factor)

            # Convert to base64
            out_buf = io.BytesIO()
            enhanced_ela.save(out_buf, format="PNG")
            ela_b64 = "data:image/png;base64," + base64.b64encode(out_buf.getvalue()).decode("utf-8")
            
            return ela_b64, round(ela_mean_diff, 3)
        except Exception as e:
            print(f"[Forensics] ELA generation error: {e}")
            return "", 0.0

    @staticmethod
    def generate_noise_residual_map(image_path: str) -> str:
        """
        Generates a noise residual visualization map.
        Subtracts Gaussian-blurred (denoised) version from grayscale original,
        amplifies residual 10x, normalizes, and applies COLORMAP_INFERNO.
        Returns base64-encoded PNG string with data URI prefix.
        """
        try:
            cv_img = cv2.imread(image_path)
            if cv_img is None:
                return ""
            gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
            denoised = cv2.GaussianBlur(gray, (5, 5), 0)
            noise_residual = cv2.subtract(gray, denoised).astype(np.float32)
            # Amplify by 10x for visibility
            amplified = noise_residual * 10.0
            # Normalize to 0-255
            amp_min, amp_max = amplified.min(), amplified.max()
            if amp_max - amp_min > 0:
                normalized = ((amplified - amp_min) / (amp_max - amp_min) * 255.0).astype(np.uint8)
            else:
                normalized = np.zeros_like(amplified, dtype=np.uint8)
            # Apply COLORMAP_INFERNO
            colored = cv2.applyColorMap(normalized, cv2.COLORMAP_INFERNO)
            _, buf = cv2.imencode(".png", colored)
            b64 = base64.b64encode(buf.tobytes()).decode("utf-8")
            return "data:image/png;base64," + b64
        except Exception as e:
            print(f"[Forensics] Noise residual map error: {e}")
            return ""

    @staticmethod
    def generate_fft_spectrum(image_path: str) -> str:
        """
        Generates a frequency domain (FFT) spectrum visualization.
        Computes 2D FFT, shifts zero-frequency to center, takes log magnitude,
        normalizes, and applies COLORMAP_JET.
        Returns base64-encoded PNG string with data URI prefix.
        """
        try:
            cv_img = cv2.imread(image_path)
            if cv_img is None:
                return ""
            gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY).astype(np.float32)
            f_transform = np.fft.fft2(gray)
            f_shift = np.fft.fftshift(f_transform)
            magnitude = np.log(1 + np.abs(f_shift))
            # Normalize to 0-255
            mag_min, mag_max = magnitude.min(), magnitude.max()
            if mag_max - mag_min > 0:
                normalized = ((magnitude - mag_min) / (mag_max - mag_min) * 255.0).astype(np.uint8)
            else:
                normalized = np.zeros_like(magnitude, dtype=np.uint8)
            colored = cv2.applyColorMap(normalized, cv2.COLORMAP_JET)
            _, buf = cv2.imencode(".png", colored)
            b64 = base64.b64encode(buf.tobytes()).decode("utf-8")
            return "data:image/png;base64," + b64
        except Exception as e:
            print(f"[Forensics] FFT spectrum error: {e}")
            return ""

    @staticmethod
    def generate_edge_map(image_path: str) -> str:
        """
        Generates a Canny edge detection visualization.
        White edges on black background, returned as 3-channel PNG.
        Returns base64-encoded PNG string with data URI prefix.
        """
        try:
            cv_img = cv2.imread(image_path)
            if cv_img is None:
                return ""
            gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            # Convert single-channel edges to 3-channel (white on black)
            edges_3ch = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
            _, buf = cv2.imencode(".png", edges_3ch)
            b64 = base64.b64encode(buf.tobytes()).decode("utf-8")
            return "data:image/png;base64," + b64
        except Exception as e:
            print(f"[Forensics] Edge map error: {e}")
            return ""

    @staticmethod
    def compute_manipulation_risk(image_path: str, cv_img=None, gray=None) -> Dict[str, Any]:
        """
        Manipulation risk detection using block-based local noise variance analysis.
        Divides the image into 32x32 blocks, computes variance per block,
        then analyses the coefficient of variation across blocks.
        Returns dict with manipulation_score, manipulation_risk, block_anomaly_count, variance_uniformity.
        """
        try:
            if cv_img is None:
                cv_img = cv2.imread(image_path)
            if cv_img is None:
                return {"manipulation_score": 0, "manipulation_risk": "LOW", "block_anomaly_count": 0, "variance_uniformity": 0.0}
            if gray is None:
                gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)

            h, w = gray.shape
            block_size = 32
            rows, cols = h // block_size, w // block_size

            if rows < 2 or cols < 2:
                return {"manipulation_score": 0, "manipulation_risk": "LOW", "block_anomaly_count": 0, "variance_uniformity": 0.0}

            g_float = gray.astype(np.float32)
            block_variances = []
            for i in range(rows):
                for j in range(cols):
                    block = g_float[i * block_size:(i + 1) * block_size, j * block_size:(j + 1) * block_size]
                    # Local noise variance: subtract block-level Gaussian blur
                    blurred = cv2.GaussianBlur(block, (5, 5), 0)
                    noise = block - blurred
                    block_variances.append(float(np.var(noise)))

            block_variances = np.array(block_variances)
            mean_var = float(np.mean(block_variances))
            std_var = float(np.std(block_variances))

            # Coefficient of variation
            coefficient_of_variation = std_var / (mean_var + 1e-8)

            # Count anomalous blocks (> 2 std from mean)
            block_anomaly_count = int(np.sum(np.abs(block_variances - mean_var) > 2.0 * std_var))

            # Risk classification
            if coefficient_of_variation > 1.5:
                manipulation_risk = "HIGH"
                manipulation_score = min(100, int(70 + (coefficient_of_variation - 1.5) * 20))
                manipulation_score = min(manipulation_score, 100)
            elif coefficient_of_variation > 0.8:
                manipulation_risk = "MEDIUM"
                manipulation_score = int(40 + (coefficient_of_variation - 0.8) * (29.0 / 0.7))
                manipulation_score = min(manipulation_score, 69)
            else:
                manipulation_risk = "LOW"
                manipulation_score = int(coefficient_of_variation / 0.8 * 39)
                manipulation_score = min(manipulation_score, 39)

            return {
                "manipulation_score": manipulation_score,
                "manipulation_risk": manipulation_risk,
                "block_anomaly_count": block_anomaly_count,
                "variance_uniformity": round(coefficient_of_variation, 4)
            }
        except Exception as e:
            print(f"[Forensics] Manipulation risk error: {e}")
            return {"manipulation_score": 0, "manipulation_risk": "LOW", "block_anomaly_count": 0, "variance_uniformity": 0.0}

    @staticmethod
    def compute_dhash(image_path: str, hash_size: int = 8) -> str:
        """
        Computes perceptual dHash (difference hash) of the image.
        Resizes to (hash_size+1, hash_size), converts to grayscale,
        compares adjacent horizontal pixels.
        Returns hex string hash.
        """
        try:
            img = Image.open(image_path)
            img = img.resize((hash_size + 1, hash_size), Image.LANCZOS)
            img = img.convert("L")
            pixels = np.array(img)
            # Compare adjacent horizontal pixels: is left pixel brighter than right?
            diff = pixels[:, 1:] > pixels[:, :-1]
            # Convert boolean array to integer hash
            hash_int = 0
            for val in diff.flatten():
                hash_int = (hash_int << 1) | int(val)
            return format(hash_int, f'0{hash_size * hash_size // 4}x')
        except Exception as e:
            print(f"[Forensics] dHash error: {e}")
            return ""

    @classmethod
    def analyze(cls, image_path: str) -> Dict[str, Any]:
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found at {image_path}")

        file_size_bytes = os.path.getsize(image_path)
        file_size_kb = round(file_size_bytes / 1024, 2)
        file_ext = os.path.splitext(image_path)[1].upper().replace(".", "")
        sha256_hash = cls.compute_sha256(image_path)

        # 1. Error Level Analysis (ELA)
        ela_image_base64, ela_discrepancy_score = cls.generate_ela_map(image_path)

        # 2. PIL EXIF & Header Extraction
        exif_raw = {}
        camera_make = None
        camera_model = None
        software_tag = None
        exposure_time = None
        f_number = None
        iso_speed = None
        focal_length = None
        has_exif = False

        try:
            with Image.open(image_path) as pil_img:
                width, height = pil_img.width, pil_img.height
                img_format = pil_img.format or file_ext
                color_mode = pil_img.mode

                raw_exif_data = pil_img._getexif()
                if raw_exif_data:
                    has_exif = True
                    for tag_id, value in raw_exif_data.items():
                        tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
                        try:
                            str_val = str(value)
                            if len(str_val) < 200:
                                exif_raw[tag_name] = str_val
                        except Exception:
                            pass

                    camera_make = exif_raw.get("Make")
                    camera_model = exif_raw.get("Model")
                    software_tag = exif_raw.get("Software")
                    exposure_time = exif_raw.get("ExposureTime")
                    f_number = exif_raw.get("FNumber")
                    iso_speed = exif_raw.get("ISOSpeedRatings")
                    focal_length = exif_raw.get("FocalLength")
        except Exception:
            width, height = 0, 0
            img_format = file_ext
            color_mode = "RGB"

        # 3. OpenCV Signal & Texture Forensics
        blur_score = 0.0
        blur_status = "Standard Sharpness"
        noise_variance = 0.0
        res_kurtosis = 3.0
        dispersion = 0.0
        hf_energy = 0.5
        mean_r, mean_g, mean_b = 0.0, 0.0, 0.0
        saturation_avg = 0.0
        edge_density = 0.0

        try:
            cv_img = cv2.imread(image_path)
            if cv_img is not None:
                # A. Blur / Sharpness check via Laplacian Variance
                gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
                laplacian = cv2.Laplacian(gray, cv2.CV_64F)
                blur_score = float(laplacian.var())
                if blur_score < 60.0:
                    blur_status = "Low Sharpness / Soft Focus"
                elif blur_score > 350.0:
                    blur_status = "High Frequency / Crisp Detail"
                else:
                    blur_status = "Standard Sharpness"

                # B. Noise variance & High-pass residual kurtosis
                gaussian_blur = cv2.GaussianBlur(gray, (5, 5), 0)
                noise_residual = cv2.subtract(gray, gaussian_blur).astype(np.float32)
                noise_variance = float(np.var(noise_residual))
                r_std = float(np.std(noise_residual))
                if r_std > 0:
                    res_kurtosis = float(np.mean((noise_residual - np.mean(noise_residual))**4) / (r_std**4 + 1e-6))
                else:
                    res_kurtosis = 3.0

                # C. Patch variance dispersion (32x32 blocks)
                p_size = 32
                hp, wp = height // p_size, width // p_size
                if hp > 1 and wp > 1:
                    g_float = gray.astype(np.float32)
                    p_vars = [float(np.var(g_float[i*p_size:(i+1)*p_size, j*p_size:(j+1)*p_size])) for i in range(min(hp, 6)) for j in range(min(wp, 6))]
                    dispersion = float(np.std(p_vars)) if p_vars else 0.0

                # D. 2D FFT High-Frequency Energy Ratio
                if width >= 64 and height >= 64:
                    crop_w, crop_h = min(width, 224), min(height, 224)
                    sub_gray = gray[:crop_h, :crop_w].astype(np.float32)
                    f_transform = np.fft.fft2(sub_gray)
                    f_shift = np.fft.fftshift(f_transform)
                    mag = np.abs(f_shift)
                    cy, cx = mag.shape[0] // 2, mag.shape[1] // 2
                    mask = np.ones_like(mag)
                    r = min(cx, cy) // 3
                    y_idx, x_idx = np.ogrid[:mag.shape[0], :mag.shape[1]]
                    mask[((y_idx - cy)**2 + (x_idx - cx)**2) <= r**2] = 0
                    hf_energy = float(np.sum(mag * mask)) / (float(np.sum(mag)) + 1e-6)

                # E. Color & Saturation Analysis
                mean_b = float(np.mean(cv_img[:, :, 0]))
                mean_g = float(np.mean(cv_img[:, :, 1]))
                mean_r = float(np.mean(cv_img[:, :, 2]))

                hsv = cv2.cvtColor(cv_img, cv2.COLOR_BGR2HSV)
                saturation_avg = float(np.mean(hsv[:, :, 1]))

                # F. Canny edge density
                edges = cv2.Canny(gray, 50, 150)
                edge_density = float(np.sum(edges > 0) / (width * height)) if (width * height) > 0 else 0.0
        except Exception as e:
            print(f"[Forensics] Signal processing error: {e}")

        # 4. Detect Generative / Editing Software signatures
        known_ai_software = ["midjourney", "stable diffusion", "dall-e", "novelai", "automatic1111", "comfyui", "photoshop", "gimp"]
        software_detected = False
        detected_software_name = "None"
        if software_tag:
            software_lower = software_tag.lower()
            for kw in known_ai_software:
                if kw in software_lower:
                    software_detected = True
                    detected_software_name = software_tag
                    break

        camera_info_available = bool(camera_make or camera_model)

        # 5. 4-Factor Risk Radar Scores (0 to 100)
        # Factor A: Frequency & Noise Consistency
        freq_consistency = min(max(round(100.0 - (noise_variance * 0.8), 1), 25.0), 98.0)
        # Factor B: Compression Error Rate
        compression_integrity = min(max(round(100.0 - (ela_discrepancy_score * 4.0), 1), 20.0), 99.0)
        # Factor C: Metadata Authenticity
        metadata_score = 95.0 if camera_info_available else (65.0 if has_exif else 40.0)
        # Factor D: Edge Gradient Smoothness
        edge_score = min(max(round(edge_density * 450.0 + 35.0, 1), 20.0), 98.0)

        # 6. Noise Residual Visualization
        noise_residual_map = ""
        try:
            noise_residual_map = cls.generate_noise_residual_map(image_path)
        except Exception as e:
            print(f"[Forensics] Noise residual map generation failed: {e}")

        # 7. FFT Spectrum Visualization
        fft_spectrum_map = ""
        try:
            fft_spectrum_map = cls.generate_fft_spectrum(image_path)
        except Exception as e:
            print(f"[Forensics] FFT spectrum generation failed: {e}")

        # 8. Edge Detection Visualization
        edge_detection_map = ""
        try:
            edge_detection_map = cls.generate_edge_map(image_path)
        except Exception as e:
            print(f"[Forensics] Edge map generation failed: {e}")

        # 9. Manipulation Risk Detection
        manipulation_analysis = {"manipulation_score": 0, "manipulation_risk": "LOW", "block_anomaly_count": 0, "variance_uniformity": 0.0}
        try:
            _cv_img = cv2.imread(image_path)
            _gray = cv2.cvtColor(_cv_img, cv2.COLOR_BGR2GRAY) if _cv_img is not None else None
            manipulation_analysis = cls.compute_manipulation_risk(image_path, cv_img=_cv_img, gray=_gray)
        except Exception as e:
            print(f"[Forensics] Manipulation risk analysis failed: {e}")

        # 10. Perceptual Hash (dHash)
        dhash_value = ""
        try:
            dhash_value = cls.compute_dhash(image_path)
        except Exception as e:
            print(f"[Forensics] dHash computation failed: {e}")

        return {
            "checksum_sha256": sha256_hash,
            "file_info": {
                "format": img_format,
                "dimensions": f"{width} x {height} px",
                "width": width,
                "height": height,
                "aspect_ratio": f"{round(width/height, 2)}:1" if height > 0 else "N/A",
                "file_size_kb": file_size_kb,
                "color_mode": color_mode
            },
            "error_level_analysis": {
                "ela_image_base64": ela_image_base64,
                "mean_discrepancy_score": ela_discrepancy_score,
                "status": "Uniform Compression" if ela_discrepancy_score < 4.5 else "Compression Discontinuity Detected"
            },
            "metadata_status": {
                "metadata_available": "YES" if has_exif else "NO",
                "camera_info_status": "Available" if camera_info_available else "Not Available",
                "editing_software_status": detected_software_name if software_detected else "Not Detected",
                "camera_make": camera_make or "Unknown",
                "camera_model": camera_model or "Unknown",
                "exposure_time": exposure_time or "N/A",
                "iso_speed": iso_speed or "N/A",
                "focal_length": focal_length or "N/A"
            },
            "signal_metrics": {
                "sharpness_laplacian_var": round(blur_score, 2),
                "sharpness_status": blur_status,
                "sensor_noise_variance": round(noise_variance, 2),
                "residual_kurtosis": round(res_kurtosis, 2),
                "patch_dispersion": round(dispersion, 2),
                "high_frequency_energy": round(hf_energy, 4),
                "average_saturation": round(saturation_avg, 2),
                "edge_density": round(edge_density, 4),
                "rgb_means": {
                    "r": round(mean_r, 1),
                    "g": round(mean_g, 1),
                    "b": round(mean_b, 1)
                }
            },
            "risk_radar": {
                "frequency_consistency": freq_consistency,
                "compression_integrity": compression_integrity,
                "metadata_authenticity": metadata_score,
                "edge_gradient_continuity": edge_score
            },
            "noise_residual_map": noise_residual_map,
            "fft_spectrum_map": fft_spectrum_map,
            "edge_detection_map": edge_detection_map,
            "manipulation_analysis": manipulation_analysis,
            "perceptual_hash": {
                "dhash": dhash_value
            },
            "forensic_disclaimer": "Digital forensics provides empirical signal evidence. Missing EXIF headers are common on web/social platforms due to automatic compression."
        }

import os
import cv2
import base64
import numpy as np
from PIL import Image
from pathlib import Path
from typing import Dict, Any, List
from ml.predictor import ImagePredictor
from config import Config

class VideoVerificationService:
    """
    Video AI Authenticity Analysis Engine:
    - Extracts sampled keyframes across the video stream
    - Evaluates each frame through the selected deep learning model (EfficientNetV2 / MobileNetV2)
    - Computes aggregated authenticity timeline and generative risk score
    - Identifies top suspicious frames with Grad-CAM visual heatmaps
    """

    @classmethod
    def analyze_video(
        cls,
        video_path: str,
        model_name: str = "efficientnetv2",
        max_frames: int = 24
    ) -> Dict[str, Any]:
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file not found: {video_path}")

        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError("Unable to decode video format. Please upload a standard MP4, MOV, or AVI video.")

        total_video_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
        duration_seconds = round(total_video_frames / fps, 2) if fps > 0 else 0.0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        # Select frame sample indices evenly spaced across duration
        if total_video_frames <= max_frames:
            frame_indices = list(range(max_frames if total_video_frames <= 0 else total_video_frames))
        else:
            frame_indices = np.linspace(0, total_video_frames - 1, max_frames, dtype=int).tolist()

        predictor = ImagePredictor()
        frame_results: List[Dict[str, Any]] = []

        temp_dir = Config.UPLOAD_FOLDER / "temp_frames"
        temp_dir.mkdir(parents=True, exist_ok=True)

        real_count = 0
        ai_count = 0
        confidences = []

        for idx, f_idx in enumerate(frame_indices):
            cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
            ret, frame = cap.read()
            if not ret or frame is None:
                continue

            timestamp_sec = round(f_idx / fps, 2) if fps > 0 else idx

            # Save temporary frame for analysis
            frame_temp_path = temp_dir / f"frame_{idx:03d}_{f_idx}.png"
            cv2.imwrite(str(frame_temp_path), frame)

            try:
                # Run frame inference with Grad-CAM enabled for sample frames
                pred_res = predictor.predict(
                    str(frame_temp_path),
                    model_name=model_name,
                    generate_gradcam=True
                )

                is_ai = pred_res["prediction"] == "AI_GENERATED"
                if is_ai:
                    ai_count += 1
                else:
                    real_count += 1

                conf = pred_res["confidence_score"]
                confidences.append(conf)

                # Create small thumbnail (160x90 or proportional)
                thumb = cv2.resize(frame, (160, 90))
                _, thumb_buf = cv2.imencode(".jpg", thumb, [int(cv2.IMWRITE_JPEG_QUALITY), 75])
                thumb_b64 = "data:image/jpeg;base64," + base64.b64encode(thumb_buf).decode("utf-8")

                frame_entry = {
                    "frame_number": int(f_idx),
                    "timestamp_seconds": timestamp_sec,
                    "timestamp_label": f"{int(timestamp_sec // 60):02d}:{int(timestamp_sec % 60):02d}",
                    "prediction": pred_res["prediction"],
                    "confidence_score": conf,
                    "raw_probability": pred_res.get("raw_probability", 0.5),
                    "verification_status": pred_res.get("verification_status", "MODERATE CONFIDENCE"),
                    "thumbnail_base64": thumb_b64,
                    "gradcam_overlay": pred_res.get("gradcam", {}).get("overlay_image_base64")
                }
                frame_results.append(frame_entry)

            finally:
                # Clean temp frame
                if frame_temp_path.exists():
                    try:
                        frame_temp_path.unlink()
                    except Exception:
                        pass

        cap.release()

        total_analyzed = len(frame_results)
        if total_analyzed == 0:
            raise ValueError("Could not extract any valid video frames for analysis.")

        ai_percentage = round((ai_count / total_analyzed) * 100.0, 1)
        real_percentage = round((real_count / total_analyzed) * 100.0, 1)
        avg_confidence = round(float(np.mean(confidences)), 2)

        # Video verdict logic:
        # If > 35% of frames show strong synthetic indicators, classify as AI-GENERATED / SYNTHETIC
        if ai_percentage >= 40.0:
            overall_verdict = "AI_GENERATED"
            verdict_badge = "AI-GENERATED / DEEPFAKE VIDEO"
            status = "HIGH RISK"
        elif ai_percentage >= 20.0:
            overall_verdict = "SUSPICIOUS_HYBRID"
            verdict_badge = "PARTIALLY SYNTHETIC / SUSPICIOUS"
            status = "MODERATE RISK"
        else:
            overall_verdict = "REAL"
            verdict_badge = "AUTHENTIC VIDEO STREAM"
            status = "LOW RISK / VERIFIED REAL"

        # Sort suspicious frames by AI probability
        suspicious_frames = sorted(
            [f for f in frame_results if f["prediction"] == "AI_GENERATED"],
            key=lambda x: x["confidence_score"],
            reverse=True
        )[:4]

        return {
            "overall_verdict": overall_verdict,
            "verdict_badge": verdict_badge,
            "risk_status": status,
            "average_confidence": avg_confidence,
            "model_used": "EfficientNetV2B0 Deep Transfer Learning CNN",
            "video_metadata": {
                "duration_seconds": duration_seconds,
                "resolution": f"{width} x {height}",
                "fps": round(fps, 1),
                "total_frames_in_video": total_video_frames,
                "frames_analyzed": total_analyzed
            },
            "frame_breakdown": {
                "real_frames_count": real_count,
                "real_percentage": real_percentage,
                "ai_frames_count": ai_count,
                "ai_percentage": ai_percentage
            },
            "top_suspicious_frames": suspicious_frames,
            "timeline": frame_results
        }

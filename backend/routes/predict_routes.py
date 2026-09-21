import os
from flask import Blueprint, request, jsonify, send_from_directory
from services.image_service import ImageService
from services.history_service import HistoryService
from ml.predictor import ImagePredictor
from config import Config

predict_bp = Blueprint("predict", __name__)
predictor = ImagePredictor()

@predict_bp.route("/predict", methods=["POST"])
def analyze_image():
    """
    Handles image upload, validation, deep learning CNN inference,
    and SQLite history persistence.
    """
    if "image" not in request.files:
        return jsonify({
            "error": "No image file provided in request. Please attach a valid file with key 'image'.",
            "code": "MISSING_FILE"
        }), 400

    file_obj = request.files["image"]
    if file_obj.filename == "":
        return jsonify({
            "error": "Empty filename provided.",
            "code": "EMPTY_FILENAME"
        }), 400

    try:
        # 1. Validate, securely store image, and extract dimensions using Pillow
        saved_info = ImageService.save_uploaded_image(file_obj)

        # 2. Invoke ML pipeline with exact preprocessing & trained CNN weights
        inference_result = predictor.predict(saved_info["file_path"])

        if not inference_result.get("is_ready", False):
            # Model weights missing/not ready
            scan_record = HistoryService.create_scan(
                filename=saved_info["saved_filename"],
                original_filename=saved_info["original_filename"],
                file_path=saved_info["file_path"],
                file_size_bytes=saved_info["file_size_bytes"],
                image_width=saved_info["width"],
                image_height=saved_info["height"],
                prediction="AWAITING_MODEL",
                confidence_score=0.0,
                model_name="MobileNetV2-Transfer-Learning-CNN",
                model_version="v1.0",
                status="PENDING_MODEL",
                details={
                    "message": inference_result.get("message"),
                    "image_metadata": inference_result.get("image_metadata")
                }
            )
            return jsonify({
                "success": True,
                "is_model_ready": False,
                "scan_id": scan_record["id"],
                "prediction": "AWAITING_MODEL",
                "confidence": 0.0,
                "confidence_score": 0.0,
                "message": inference_result.get("message"),
                "file_info": {
                    "filename": saved_info["saved_filename"],
                    "original_filename": saved_info["original_filename"],
                    "file_size_bytes": saved_info["file_size_bytes"],
                    "width": saved_info["width"],
                    "height": saved_info["height"],
                    "image_url": f"/api/uploads/{saved_info['saved_filename']}"
                },
                "timestamp": str(scan_record["created_at"]),
                "created_at": str(scan_record["created_at"])
            }), 200

        # 3. Save actual prediction to SQLite database
        scan_record = HistoryService.create_scan(
            filename=saved_info["saved_filename"],
            original_filename=saved_info["original_filename"],
            file_path=saved_info["file_path"],
            file_size_bytes=saved_info["file_size_bytes"],
            image_width=saved_info["width"],
            image_height=saved_info["height"],
            prediction=inference_result["prediction"],
            confidence_score=inference_result["confidence_score"],
            model_name="MobileNetV2-Transfer-Learning-CNN",
            model_version="v1.0",
            status="COMPLETED",
            details={
                "raw_probability": inference_result.get("raw_probability"),
                "image_metadata": inference_result.get("image_metadata")
            }
        )

        # 4. Return sanitized JSON without exposing host filesystem paths
        return jsonify({
            "success": True,
            "is_model_ready": True,
            "scan_id": scan_record["id"],
            "prediction": inference_result["prediction"],
            "confidence": inference_result["confidence_score"],
            "confidence_score": inference_result["confidence_score"],
            "raw_probability": inference_result.get("raw_probability"),
            "file_info": {
                "filename": saved_info["saved_filename"],
                "original_filename": saved_info["original_filename"],
                "file_size_bytes": saved_info["file_size_bytes"],
                "width": saved_info["width"],
                "height": saved_info["height"],
                "image_url": f"/api/uploads/{saved_info['saved_filename']}"
            },
            "timestamp": str(scan_record["created_at"]),
            "created_at": str(scan_record["created_at"])
        }), 200

    except ValueError as ve:
        return jsonify({
            "error": str(ve),
            "code": "VALIDATION_ERROR"
        }), 400
    except Exception as e:
        return jsonify({
            "error": f"Internal inference error: {str(e)}",
            "code": "SERVER_ERROR"
        }), 500

@predict_bp.route("/uploads/<filename>", methods=["GET"])
def get_uploaded_image(filename):
    """
    Serves stored upload images for frontend previewing.
    """
    return send_from_directory(str(Config.UPLOAD_FOLDER), filename)

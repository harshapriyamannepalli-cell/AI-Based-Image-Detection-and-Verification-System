import os
import json
from flask import Blueprint, request, jsonify, send_from_directory, Response
from services.image_service import ImageService
from services.history_service import HistoryService
from services.video_service import VideoVerificationService
from services.report_service import ReportService
from ml.predictor import ImagePredictor
from ml.model_loader import ModelLoader
from config import Config

predict_bp = Blueprint("predict", __name__)
predictor = ImagePredictor()

@predict_bp.route("/predict", methods=["POST"])
def analyze_image():
    """
    Handles single image upload, validation, deep learning CNN inference,
    forensics, ELA, Grad-CAM generation, and SQLite history persistence.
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
        # 1. Validate, securely store image, and extract dimensions
        saved_info = ImageService.save_uploaded_image(file_obj)

        # Duplicate detection check via SHA-256
        import hashlib
        sha256 = hashlib.sha256()
        with open(saved_info["file_path"], "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                sha256.update(chunk)
        file_hash = sha256.hexdigest()

        duplicate_info = None
        try:
            from database.db import get_standalone_db
            conn = get_standalone_db()
            prev_row = conn.execute(
                "SELECT id, prediction, confidence_score, created_at FROM scans WHERE file_hash = ? ORDER BY created_at DESC LIMIT 1",
                (file_hash,)
            ).fetchone()
            conn.close()
            if prev_row:
                duplicate_info = {
                    "is_duplicate": True,
                    "previous_scan_id": prev_row["id"],
                    "previous_prediction": prev_row["prediction"],
                    "previous_confidence": prev_row["confidence_score"],
                    "previous_date": str(prev_row["created_at"])
                }
        except Exception as e:
            print(f"[Duplicate Check] {e}")

        # 2. Invoke ML pipeline with EfficientNetV2B0
        inference_result = predictor.predict(
            saved_info["file_path"],
            model_name="efficientnetv2",
            generate_gradcam=True
        )

        model_display = inference_result.get("model_info", {}).get("name", "EfficientNetV2B0")

        if not inference_result.get("is_ready", False):
            scan_record = HistoryService.create_scan(
                filename=saved_info["saved_filename"],
                original_filename=saved_info["original_filename"],
                file_path=saved_info["file_path"],
                file_size_bytes=saved_info["file_size_bytes"],
                image_width=saved_info["width"],
                image_height=saved_info["height"],
                prediction="AWAITING_MODEL",
                confidence_score=0.0,
                model_name=model_display,
                model_version="v2.0",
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
        p_hash = inference_result.get("perceptual_hash", {}).get("dhash", "")
        scan_record = HistoryService.create_scan(
            media_type="IMAGE",
            filename=saved_info["saved_filename"],
            original_filename=saved_info["original_filename"],
            file_path=saved_info["file_path"],
            file_size_bytes=saved_info["file_size_bytes"],
            image_width=saved_info["width"],
            image_height=saved_info["height"],
            frames_analyzed=1,
            prediction=inference_result["prediction"],
            confidence_score=inference_result["confidence_score"],
            model_name=model_display,
            model_version="v2.0",
            status="COMPLETED",
            file_hash=file_hash,
            perceptual_hash=p_hash,
            manipulation_risk=inference_result.get("manipulation_risk", "LOW"),
            assessment=inference_result.get("assessment"),
            details={
                "raw_probability": inference_result.get("raw_probability"),
                "verification_status": inference_result.get("verification_status"),
                "status_description": inference_result.get("status_description"),
                "assessment": inference_result.get("assessment"),
                "manipulation_risk": inference_result.get("manipulation_risk"),
                "model_info": inference_result.get("model_info"),
                "forensics": inference_result.get("forensics"),
                "image_metadata": inference_result.get("image_metadata")
            }
        )

        # 4. Return complete response payload
        return jsonify({
            "success": True,
            "is_model_ready": True,
            "scan_id": scan_record["id"],
            "media_type": "IMAGE",
            "prediction": inference_result["prediction"],
            "confidence": inference_result["confidence_score"],
            "confidence_score": inference_result["confidence_score"],
            "raw_probability": inference_result.get("raw_probability"),
            "verification_status": inference_result.get("verification_status"),
            "status_description": inference_result.get("status_description"),
            "assessment": inference_result.get("assessment"),
            "manipulation_risk": inference_result.get("manipulation_risk"),
            "perceptual_hash": inference_result.get("perceptual_hash"),
            "duplicate_detection": duplicate_info,
            "model_info": inference_result.get("model_info"),
            "forensics": inference_result.get("forensics"),
            "gradcam": inference_result.get("gradcam"),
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

@predict_bp.route("/predict-batch", methods=["POST"])
def analyze_batch():
    """
    Handles multiple image uploads in a single batch request.
    """
    if "images" not in request.files:
        return jsonify({"error": "No images provided in batch request. Key must be 'images'.", "code": "MISSING_FILES"}), 400

    files = request.files.getlist("images")
    if not files:
        return jsonify({"error": "Empty file list.", "code": "EMPTY_BATCH"}), 400

    batch_results = []
    real_count = 0
    ai_count = 0

    for file_obj in files[:10]: # Limit to 10 images per batch for speed
        if file_obj.filename == "":
            continue
        try:
            saved_info = ImageService.save_uploaded_image(file_obj)
            res = predictor.predict(saved_info["file_path"], generate_gradcam=False)
            
            is_ai = res["prediction"] == "AI_GENERATED"
            if is_ai:
                ai_count += 1
            else:
                real_count += 1

            scan_record = HistoryService.create_scan(
                media_type="IMAGE",
                filename=saved_info["saved_filename"],
                original_filename=saved_info["original_filename"],
                file_path=saved_info["file_path"],
                file_size_bytes=saved_info["file_size_bytes"],
                image_width=saved_info["width"],
                image_height=saved_info["height"],
                frames_analyzed=1,
                prediction=res["prediction"],
                confidence_score=res["confidence_score"],
                model_name="EfficientNetV2B0-Deep-CNN",
                status="COMPLETED",
                details={
                    "verification_status": res.get("verification_status"),
                    "raw_probability": res.get("raw_probability")
                }
            )

            batch_results.append({
                "scan_id": scan_record["id"],
                "media_type": "IMAGE",
                "filename": saved_info["original_filename"],
                "image_url": f"/api/uploads/{saved_info['saved_filename']}",
                "prediction": res["prediction"],
                "confidence": res["confidence_score"],
                "verification_status": res["verification_status"]
            })
        except Exception as e:
            print(f"[Batch] Failed processing {file_obj.filename}: {e}")

    total = len(batch_results)
    return jsonify({
        "success": True,
        "total_analyzed": total,
        "real_count": real_count,
        "ai_count": ai_count,
        "results": batch_results
    }), 200

@predict_bp.route("/predict-video", methods=["POST"])
def analyze_video():
    """
    Handles video upload (.mp4, .mov, .avi) and executes frame-by-frame AI detection,
    and persists the completed verification result into SQLite History.
    """
    file_obj = request.files.get("video") or request.files.get("file")
    if not file_obj or file_obj.filename == "":
        return jsonify({
            "error": "No video file provided. Please attach video file with key 'video' or 'file'.",
            "code": "MISSING_VIDEO"
        }), 400

    ext = os.path.splitext(file_obj.filename)[1].lower()
    if ext not in [".mp4", ".mov", ".avi", ".webm", ".mkv"]:
        return jsonify({"error": "Unsupported video format. Allowed: MP4, MOV, AVI, WEBM", "code": "INVALID_FORMAT"}), 400

    import uuid
    saved_filename = f"video_{uuid.uuid4().hex[:12]}{ext}"
    video_path = Config.UPLOAD_FOLDER / saved_filename
    file_obj.save(str(video_path))

    try:
        results = VideoVerificationService.analyze_video(str(video_path), model_name="efficientnetv2")
        results["video_url"] = f"/api/uploads/{saved_filename}"
        results["filename"] = file_obj.filename

        # Save representative thumbnail to uploads folder to avoid bloated database rows
        thumb_filename = f"thumb_{os.path.splitext(saved_filename)[0]}.jpg"
        thumb_disk_path = Config.UPLOAD_FOLDER / thumb_filename
        thumb_url = f"/api/uploads/{thumb_filename}"
        
        raw_b64 = None
        if results.get("top_suspicious_frames") and len(results["top_suspicious_frames"]) > 0:
            raw_b64 = results["top_suspicious_frames"][0].get("thumbnail_base64")
        elif results.get("timeline") and len(results["timeline"]) > 0:
            raw_b64 = results["timeline"][0].get("thumbnail_base64")

        if raw_b64 and "," in raw_b64:
            try:
                import base64
                b64_data = raw_b64.split(",", 1)[1]
                with open(thumb_disk_path, "wb") as tf:
                    tf.write(base64.b64decode(b64_data))
            except Exception as e:
                print(f"[Thumbnail Save Error] {e}")
                thumb_url = None
        else:
            thumb_url = None

        # Parse resolution width/height if available
        res_str = str(results.get("video_metadata", {}).get("resolution", ""))
        w, h = 0, 0
        if "x" in res_str:
            parts = res_str.split("x")
            try:
                w, h = int(parts[0].strip()), int(parts[1].strip())
            except ValueError:
                pass

        file_size = os.path.getsize(str(video_path)) if os.path.exists(str(video_path)) else 0
        frames_count = results.get("video_metadata", {}).get("frames_analyzed", 1)
        pred_verdict = results.get("overall_verdict", "REAL")
        avg_conf = results.get("average_confidence", 0.0)

        # Persist video analysis in SQLite History
        scan_record = HistoryService.create_scan(
            media_type="VIDEO",
            filename=saved_filename,
            original_filename=file_obj.filename,
            file_path=str(video_path),
            file_size_bytes=file_size,
            image_width=w,
            image_height=h,
            frames_analyzed=frames_count,
            thumbnail_url=thumb_url,
            prediction=pred_verdict,
            confidence_score=avg_conf,
            model_name="EfficientNetV2B0-Deep-CNN",
            model_version="v2.0",
            status="COMPLETED",
            details=results
        )

        results["scan_id"] = scan_record["id"]
        results["media_type"] = "VIDEO"
        results["prediction"] = pred_verdict
        results["confidence_score"] = avg_conf
        results["confidence"] = avg_conf
        results["frames_analyzed"] = frames_count
        results["thumbnail_url"] = thumb_url
        results["created_at"] = str(scan_record["created_at"])
        results["timestamp"] = str(scan_record["created_at"])

        return jsonify(results), 200
    except Exception as e:
        return jsonify({"error": f"Video analysis error: {str(e)}", "code": "VIDEO_ERROR"}), 500

@predict_bp.route("/report/<int:scan_id>", methods=["GET"])
def get_scan_report(scan_id):
    """
    Generates downloadable verification report (HTML / JSON).
    """
    format_type = request.args.get("format", "html").lower()
    scan = HistoryService.get_scan_by_id(scan_id)
    if not scan:
        return jsonify({"error": "Scan record not found."}), 404

    if format_type == "json":
        return jsonify(scan), 200

    html_content = ReportService.generate_html_report(scan)
    return Response(html_content, mimetype="text/html")

@predict_bp.route("/verification/<int:scan_id>/forensics", methods=["GET"])
def get_forensics_detail(scan_id):
    """
    Returns full forensic breakdown, risk indicators, and signals for a scan.
    """
    scan = HistoryService.get_scan_by_id(scan_id)
    if not scan:
        return jsonify({"error": "Scan record not found.", "code": "NOT_FOUND"}), 404
    details = scan.get("details", {})
    return jsonify({
        "success": True,
        "scan_id": scan_id,
        "prediction": scan.get("prediction"),
        "confidence": scan.get("confidence_score"),
        "assessment": scan.get("assessment", ""),
        "manipulation_risk": scan.get("manipulation_risk", "LOW"),
        "file_hash": scan.get("file_hash", ""),
        "perceptual_hash": scan.get("perceptual_hash", ""),
        "forensics": details.get("forensics", {})
    }), 200

@predict_bp.route("/uploads/<filename>", methods=["GET"])
def get_uploaded_image(filename):
    """
    Serves stored upload images and videos for frontend previewing.
    """
    return send_from_directory(str(Config.UPLOAD_FOLDER), filename)

@predict_bp.route("/samples", methods=["GET"])
def list_sample_images():
    """
    Returns a curated gallery of test samples (Real vs AI) for instant evaluation.
    """
    samples_dir = Config.UPLOAD_FOLDER / "samples"
    samples = [
        {
            "id": "real-1",
            "filename": "real_sample_1.png",
            "title": "Natural Crop Harvest",
            "type": "REAL",
            "category": "Agriculture",
            "url": "/api/samples/real_sample_1.png"
        },
        {
            "id": "real-2",
            "filename": "real_sample_2.png",
            "title": "Farm Field & Soil",
            "type": "REAL",
            "category": "Agriculture",
            "url": "/api/samples/real_sample_2.png"
        },
        {
            "id": "real-3",
            "filename": "real_sample_3.png",
            "title": "Rural Landscape",
            "type": "REAL",
            "category": "Landscape",
            "url": "/api/samples/real_sample_3.png"
        },
        {
            "id": "ai-1",
            "filename": "ai_sample_1.png",
            "title": "AI Synthesized Field",
            "type": "AI_GENERATED",
            "category": "Diffusion AI",
            "url": "/api/samples/ai_sample_1.png"
        },
        {
            "id": "ai-2",
            "filename": "ai_sample_2.png",
            "title": "Generative Produce",
            "type": "AI_GENERATED",
            "category": "Diffusion AI",
            "url": "/api/samples/ai_sample_2.png"
        },
        {
            "id": "ai-3",
            "filename": "ai_sample_3.png",
            "title": "Synthetic Tractor Farm",
            "type": "AI_GENERATED",
            "category": "Diffusion AI",
            "url": "/api/samples/ai_sample_3.png"
        }
    ]
    return jsonify({"success": True, "samples": samples}), 200

@predict_bp.route("/samples/<filename>", methods=["GET"])
def get_sample_image(filename):
    """
    Serves sample benchmark image files.
    """
    samples_dir = Config.UPLOAD_FOLDER / "samples"
    return send_from_directory(str(samples_dir), filename)


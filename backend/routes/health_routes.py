from flask import Blueprint, jsonify
from database.db import get_db
from ml.predictor import ImagePredictor
from config import Config

health_bp = Blueprint("health", __name__)
predictor = ImagePredictor()

@health_bp.route("/health", methods=["GET"])
def health_check():
    """
    Comprehensive system health check for backend, database, and ML status.
    """
    db_status = "healthy"
    try:
        db = get_db()
        db.execute("SELECT 1").fetchone()
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    ml_status = predictor.get_status()

    return jsonify({
        "status": "online",
        "service": "AI-Generated Image Detection API",
        "version": "1.0.0",
        "database": db_status,
        "ml_engine": ml_status,
        "uploads_ready": Config.UPLOAD_FOLDER.exists()
    }), 200

@health_bp.route("/ml/status", methods=["GET"])
def ml_status():
    """
    Returns granular information on the ML model subsystem.
    """
    status = predictor.get_status()
    return jsonify(status), 200

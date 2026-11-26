from flask import Blueprint, request, jsonify
from services.history_service import HistoryService

history_bp = Blueprint("history", __name__)

@history_bp.route("/history", methods=["GET"])
def get_history():
    """
    Returns paginated list of previous scans (Images & Videos).
    Query params: limit (default 50), offset (default 0), media_type (default None).
    """
    try:
        limit = int(request.args.get("limit", 50))
        offset = int(request.args.get("offset", 0))
    except ValueError:
        limit = 50
        offset = 0

    media_type = request.args.get("media_type")

    scans = HistoryService.get_recent_scans(limit=limit, offset=offset, media_type=media_type)
    return jsonify({
        "success": True,
        "count": len(scans),
        "limit": limit,
        "offset": offset,
        "data": scans
    }), 200

@history_bp.route("/history/<int:scan_id>", methods=["GET"])
def get_scan(scan_id):
    """
    Fetches detailed metadata for a single scan.
    """
    scan = HistoryService.get_scan_by_id(scan_id)
    if not scan:
        return jsonify({"error": "Scan not found", "code": "NOT_FOUND"}), 404
    return jsonify({"success": True, "data": scan}), 200

@history_bp.route("/history/<int:scan_id>", methods=["DELETE"])
def delete_scan(scan_id):
    """
    Removes a scan record from the database.
    """
    deleted = HistoryService.delete_scan(scan_id)
    if not deleted:
        return jsonify({"error": "Scan not found or already deleted", "code": "NOT_FOUND"}), 404
    return jsonify({"success": True, "message": "Scan record deleted successfully."}), 200

@history_bp.route("/analytics", methods=["GET"])
def get_analytics():
    """
    Calculates and returns summary statistics for the community dashboard.
    """
    analytics = HistoryService.get_analytics_summary()
    return jsonify({
        "success": True,
        "data": analytics
    }), 200

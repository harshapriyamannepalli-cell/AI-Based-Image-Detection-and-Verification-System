import json
import sqlite3
from typing import List, Dict, Any, Optional
from database.db import get_db

class HistoryService:
    @staticmethod
    def create_scan(
        filename: str,
        original_filename: str,
        file_path: str,
        file_size_bytes: int,
        image_width: int,
        image_height: int,
        prediction: str,
        confidence_score: float,
        model_name: str = "MobileNetV2-Transfer-Learning-CNN",
        model_version: str = "v1.0",
        status: str = "COMPLETED",
        details: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Inserts a new scan record into the SQLite database.
        """
        db = get_db()
        cursor = db.cursor()
        details_json = json.dumps(details) if details else "{}"

        cursor.execute(
            """
            INSERT INTO scans (
                filename, original_filename, file_path, file_size_bytes,
                image_width, image_height, prediction, confidence_score,
                model_name, model_version, status, details_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                filename, original_filename, file_path, file_size_bytes,
                image_width, image_height, prediction, confidence_score,
                model_name, model_version, status, details_json
            )
        )
        db.commit()
        scan_id = cursor.lastrowid
        return HistoryService.get_scan_by_id(scan_id)

    @staticmethod
    def get_recent_scans(limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """
        Retrieve paginated list of scans. Omits internal filesystem paths.
        """
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            """
            SELECT id, filename, original_filename, file_size_bytes,
                   image_width, image_height, prediction, confidence_score,
                   model_name, model_version, status, created_at
            FROM scans
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset)
        )
        rows = cursor.fetchall()
        scans = []
        for row in rows:
            data = dict(row)
            data["image_url"] = f"/api/uploads/{data['filename']}"
            data["confidence"] = data["confidence_score"]
            scans.append(data)
        return scans

    @staticmethod
    def get_scan_by_id(scan_id: int) -> Optional[Dict[str, Any]]:
        """
        Fetch a specific scan by ID. Omits internal filesystem paths.
        """
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            """
            SELECT id, filename, original_filename, file_size_bytes,
                   image_width, image_height, prediction, confidence_score,
                   model_name, model_version, status, details_json, created_at
            FROM scans
            WHERE id = ?
            """,
            (scan_id,)
        )
        row = cursor.fetchone()
        if row is None:
            return None
        data = dict(row)
        data["image_url"] = f"/api/uploads/{data['filename']}"
        data["confidence"] = data["confidence_score"]
        if data.get("details_json"):
            try:
                data["details"] = json.loads(data["details_json"])
            except Exception:
                data["details"] = {}
        return data

    @staticmethod
    def delete_scan(scan_id: int) -> bool:
        """
        Deletes a scan entry from the database.
        """
        db = get_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM scans WHERE id = ?", (scan_id,))
        db.commit()
        return cursor.rowcount > 0

    @staticmethod
    def get_analytics_summary() -> Dict[str, Any]:
        """
        Calculates aggregate statistics across all recorded scans.
        """
        db = get_db()
        cursor = db.cursor()

        # Total count and averages
        cursor.execute(
            """
            SELECT 
                COUNT(*) as total_scans,
                COALESCE(AVG(confidence_score), 0.0) as avg_confidence,
                COALESCE(SUM(CASE WHEN prediction = 'REAL' THEN 1 ELSE 0 END), 0) as real_count,
                COALESCE(SUM(CASE WHEN prediction = 'AI_GENERATED' THEN 1 ELSE 0 END), 0) as ai_count
            FROM scans
            WHERE status = 'COMPLETED'
            """
        )
        stats = dict(cursor.fetchone())

        total = stats["total_scans"]
        real_count = stats["real_count"]
        ai_count = stats["ai_count"]

        real_pct = round((real_count / total * 100), 1) if total > 0 else 0.0
        ai_pct = round((ai_count / total * 100), 1) if total > 0 else 0.0

        # Recent 7-day timeline breakdown
        cursor.execute(
            """
            SELECT DATE(created_at) as scan_date, COUNT(*) as count,
                   COALESCE(SUM(CASE WHEN prediction = 'REAL' THEN 1 ELSE 0 END), 0) as real_count,
                   COALESCE(SUM(CASE WHEN prediction = 'AI_GENERATED' THEN 1 ELSE 0 END), 0) as ai_count
            FROM scans
            GROUP BY DATE(created_at)
            ORDER BY scan_date DESC
            LIMIT 7
            """
        )
        timeline = [dict(r) for r in cursor.fetchall()]

        return {
            "total_scans": total,
            "real_count": real_count,
            "ai_count": ai_count,
            "real_percentage": real_pct,
            "ai_percentage": ai_pct,
            "average_confidence": round(stats["avg_confidence"], 1),
            "recent_activity": timeline
        }

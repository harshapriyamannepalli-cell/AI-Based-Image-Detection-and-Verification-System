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
        model_name: str = "EfficientNetV2B0-Deep-CNN",
        model_version: str = "v2.0",
        status: str = "COMPLETED",
        details: Optional[Dict[str, Any]] = None,
        media_type: str = "IMAGE",
        frames_analyzed: int = 1,
        thumbnail_url: Optional[str] = None,
        file_hash: Optional[str] = None,
        perceptual_hash: Optional[str] = None,
        manipulation_risk: Optional[str] = "LOW",
        assessment: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Inserts a new scan record (IMAGE or VIDEO) into the SQLite database.
        """
        db = get_db()
        cursor = db.cursor()
        details_json = json.dumps(details) if details else "{}"

        cursor.execute(
            """
            INSERT INTO scans (
                media_type, filename, original_filename, file_path, file_size_bytes,
                image_width, image_height, frames_analyzed, thumbnail_url,
                prediction, confidence_score, model_name, model_version, status, details_json,
                file_hash, perceptual_hash, manipulation_risk, assessment
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                media_type, filename, original_filename, file_path, file_size_bytes,
                image_width, image_height, frames_analyzed, thumbnail_url,
                prediction, confidence_score, model_name, model_version, status, details_json,
                file_hash, perceptual_hash, manipulation_risk, assessment
            )
        )
        db.commit()
        scan_id = cursor.lastrowid
        return HistoryService.get_scan_by_id(scan_id)

    @staticmethod
    def get_recent_scans(
        limit: int = 50,
        offset: int = 0,
        media_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve paginated list of scans (Images & Videos).
        """
        db = get_db()
        cursor = db.cursor()
        
        query = """
            SELECT id, media_type, filename, original_filename, file_size_bytes,
                   image_width, image_height, frames_analyzed, thumbnail_url,
                   prediction, confidence_score, model_name, model_version,
                   status, details_json, created_at,
                   file_hash, perceptual_hash, manipulation_risk, assessment
            FROM scans
        """
        params = []
        
        if media_type and media_type.upper() in ["IMAGE", "VIDEO"]:
            query += " WHERE UPPER(media_type) = ?"
            params.append(media_type.upper())
            
        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        scans = []
        for row in rows:
            data = dict(row)
            mtype = data.get("media_type") or "IMAGE"
            data["media_type"] = mtype.upper()
            
            # Form image/video preview URL
            if data["media_type"] == "VIDEO":
                data["video_url"] = f"/api/uploads/{data['filename']}"
                data["image_url"] = data.get("thumbnail_url") or f"/api/uploads/{data['filename']}"
            else:
                data["image_url"] = f"/api/uploads/{data['filename']}"
                
            data["confidence"] = data["confidence_score"]
            data["frames_analyzed"] = data.get("frames_analyzed") or 1
            
            if data.get("details_json"):
                try:
                    data["details"] = json.loads(data["details_json"])
                except Exception:
                    data["details"] = {}
            else:
                data["details"] = {}
            scans.append(data)
        return scans

    @staticmethod
    def get_scan_by_id(scan_id: int) -> Optional[Dict[str, Any]]:
        """
        Fetch a specific scan by ID.
        """
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            """
            SELECT id, media_type, filename, original_filename, file_size_bytes,
                   image_width, image_height, frames_analyzed, thumbnail_url,
                   prediction, confidence_score, model_name, model_version,
                   status, details_json, created_at,
                   file_hash, perceptual_hash, manipulation_risk, assessment
            FROM scans
            WHERE id = ?
            """,
            (scan_id,)
        )
        row = cursor.fetchone()
        if row is None:
            return None
        data = dict(row)
        mtype = data.get("media_type") or "IMAGE"
        data["media_type"] = mtype.upper()
        
        if data["media_type"] == "VIDEO":
            data["video_url"] = f"/api/uploads/{data['filename']}"
            data["image_url"] = data.get("thumbnail_url") or f"/api/uploads/{data['filename']}"
        else:
            data["image_url"] = f"/api/uploads/{data['filename']}"
            
        data["confidence"] = data["confidence_score"]
        data["frames_analyzed"] = data.get("frames_analyzed") or 1
        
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
        Calculates simple community aggregate statistics across all recorded scans (images & videos).
        """
        db = get_db()
        cursor = db.cursor()

        # Total counts, images vs videos, real vs ai, and averages
        cursor.execute(
            """
            SELECT 
                COUNT(*) as total_scans,
                COALESCE(SUM(CASE WHEN media_type = 'VIDEO' THEN 1 ELSE 0 END), 0) as total_videos,
                COALESCE(SUM(CASE WHEN media_type != 'VIDEO' OR media_type IS NULL THEN 1 ELSE 0 END), 0) as total_images,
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
        total_images = stats["total_images"]
        total_videos = stats["total_videos"]

        real_pct = round((real_count / total * 100), 1) if total > 0 else 0.0
        ai_pct = round((ai_count / total * 100), 1) if total > 0 else 0.0

        # Recent 7-day activity timeline
        cursor.execute(
            """
            SELECT DATE(created_at) as scan_date, COUNT(*) as count,
                   COALESCE(SUM(CASE WHEN prediction = 'REAL' THEN 1 ELSE 0 END), 0) as real_count,
                   COALESCE(SUM(CASE WHEN prediction = 'AI_GENERATED' THEN 1 ELSE 0 END), 0) as ai_count,
                   COALESCE(SUM(CASE WHEN media_type = 'VIDEO' THEN 1 ELSE 0 END), 0) as video_count,
                   COALESCE(SUM(CASE WHEN media_type != 'VIDEO' OR media_type IS NULL THEN 1 ELSE 0 END), 0) as image_count
            FROM scans
            GROUP BY DATE(created_at)
            ORDER BY scan_date DESC
            LIMIT 7
            """
        )
        timeline = [dict(r) for r in cursor.fetchall()]

        # Recent 5 analyses for the quick dashboard widget
        cursor.execute(
            """
            SELECT id, media_type, filename, original_filename, prediction,
                   confidence_score, frames_analyzed, created_at
            FROM scans
            ORDER BY created_at DESC
            LIMIT 5
            """
        )
        recent_scans = [dict(r) for r in cursor.fetchall()]

        return {
            "total_scans": total,
            "total_images": total_images,
            "total_videos": total_videos,
            "real_count": real_count,
            "ai_count": ai_count,
            "real_percentage": real_pct,
            "ai_percentage": ai_pct,
            "average_confidence": round(stats["avg_confidence"], 1),
            "recent_activity": timeline,
            "recent_scans": recent_scans
        }

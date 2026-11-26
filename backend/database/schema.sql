-- SQLite Schema for AI-Generated Image & Video Detector Project

CREATE TABLE IF NOT EXISTS scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    media_type TEXT DEFAULT 'IMAGE',   -- 'IMAGE' or 'VIDEO'
    filename TEXT NOT NULL,
    original_filename TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_size_bytes INTEGER DEFAULT 0,
    image_width INTEGER DEFAULT 0,
    image_height INTEGER DEFAULT 0,
    frames_analyzed INTEGER DEFAULT 1,
    thumbnail_url TEXT,
    prediction TEXT NOT NULL,          -- 'REAL' or 'AI_GENERATED'
    confidence_score REAL NOT NULL,    -- 0.0 to 100.0
    model_name TEXT DEFAULT 'EfficientNetV2B0-Deep-CNN',
    model_version TEXT DEFAULT 'v2.0',
    status TEXT DEFAULT 'COMPLETED',   -- 'COMPLETED', 'FAILED', 'PENDING'
    details_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_scans_created_at ON scans(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_scans_prediction ON scans(prediction);
CREATE INDEX IF NOT EXISTS idx_scans_media_type ON scans(media_type);

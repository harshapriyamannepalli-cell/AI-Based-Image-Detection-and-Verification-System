-- SQLite Schema for AI-Generated Image Detector Project

CREATE TABLE IF NOT EXISTS scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    original_filename TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_size_bytes INTEGER DEFAULT 0,
    image_width INTEGER DEFAULT 0,
    image_height INTEGER DEFAULT 0,
    prediction TEXT NOT NULL,          -- 'REAL' or 'AI_GENERATED'
    confidence_score REAL NOT NULL,    -- 0.0 to 100.0
    model_name TEXT DEFAULT 'Pretrained-CNN-Transfer',
    model_version TEXT DEFAULT 'v1.0',
    status TEXT DEFAULT 'COMPLETED',   -- 'COMPLETED', 'FAILED', 'PENDING'
    details_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_scans_created_at ON scans(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_scans_prediction ON scans(prediction);

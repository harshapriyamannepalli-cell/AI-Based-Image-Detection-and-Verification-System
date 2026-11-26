import sqlite3
from flask import g
from config import DATABASE_PATH, SCHEMA_PATH

def get_db():
    """
    Connect to the SQLite database. Opens a unique connection for each request context.
    """
    if "db" not in g:
        g.db = sqlite3.connect(
            str(DATABASE_PATH),
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row
    return g.db

def get_standalone_db():
    """
    Get a direct connection outside Flask application context (e.g. for scripts or init).
    """
    conn = sqlite3.connect(str(DATABASE_PATH), detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    return conn

def close_db(e=None):
    """
    Closes the database connection at the end of the request.
    """
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    """
    Initialize SQLite tables using schema.sql and apply any necessary column migrations.
    """
    conn = get_standalone_db()
    cursor = conn.cursor()
    
    # 1. Base table creation if not exists
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS scans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT NOT NULL,
        original_filename TEXT NOT NULL,
        file_path TEXT NOT NULL,
        file_size_bytes INTEGER DEFAULT 0,
        image_width INTEGER DEFAULT 0,
        image_height INTEGER DEFAULT 0,
        prediction TEXT NOT NULL,
        confidence_score REAL NOT NULL,
        model_name TEXT DEFAULT 'EfficientNetV2B0-Deep-CNN',
        model_version TEXT DEFAULT 'v2.0',
        status TEXT DEFAULT 'COMPLETED',
        details_json TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    
    # 2. Migration: Add columns if missing
    cursor.execute("PRAGMA table_info(scans)")
    existing_cols = {row[1] for row in cursor.fetchall()}
    
    if "media_type" not in existing_cols:
        cursor.execute("ALTER TABLE scans ADD COLUMN media_type TEXT DEFAULT 'IMAGE'")
    if "frames_analyzed" not in existing_cols:
        cursor.execute("ALTER TABLE scans ADD COLUMN frames_analyzed INTEGER DEFAULT 1")
    if "thumbnail_url" not in existing_cols:
        cursor.execute("ALTER TABLE scans ADD COLUMN thumbnail_url TEXT DEFAULT NULL")
    if "user_id" not in existing_cols:
        cursor.execute("ALTER TABLE scans ADD COLUMN user_id INTEGER")
    if "uncertain" not in existing_cols:
        cursor.execute("ALTER TABLE scans ADD COLUMN uncertain INTEGER DEFAULT 0")
    if "explanation" not in existing_cols:
        cursor.execute("ALTER TABLE scans ADD COLUMN explanation TEXT DEFAULT ''")
    if "file_hash" not in existing_cols:
        cursor.execute("ALTER TABLE scans ADD COLUMN file_hash TEXT DEFAULT NULL")
    if "perceptual_hash" not in existing_cols:
        cursor.execute("ALTER TABLE scans ADD COLUMN perceptual_hash TEXT DEFAULT NULL")
    if "manipulation_risk" not in existing_cols:
        cursor.execute("ALTER TABLE scans ADD COLUMN manipulation_risk TEXT DEFAULT 'LOW'")
    if "assessment" not in existing_cols:
        cursor.execute("ALTER TABLE scans ADD COLUMN assessment TEXT DEFAULT NULL")

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            mobile TEXT NOT NULL UNIQUE,
            email TEXT UNIQUE,
            password_hash TEXT NOT NULL,
            theme_preference TEXT DEFAULT 'system',
            notifications_enabled INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
    )

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_scans_created_at ON scans(created_at DESC);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_scans_prediction ON scans(prediction);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_scans_media_type ON scans(media_type);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_scans_user_id ON scans(user_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_scans_file_hash ON scans(file_hash);")
    
    conn.commit()
    conn.close()
    print("[Database] SQLite database initialized and verified successfully.")

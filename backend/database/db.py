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
    Initialize SQLite tables using schema.sql.
    """
    conn = get_standalone_db()
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()
    print("[Database] SQLite database initialized successfully.")

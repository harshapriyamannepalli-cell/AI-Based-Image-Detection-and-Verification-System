import sys
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

db_path = BASE_DIR / "database" / "detector.db"
conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

cursor.execute("SELECT id, original_filename, filename, prediction, confidence_score FROM scans ORDER BY id ASC")
rows = cursor.fetchall()
conn.close()

print(f"Total scans in database: {len(rows)}")
for r in rows:
    print(f"ID #{r[0]:<3} | {r[1]:<35} | {r[3]:<12} | Conf: {r[4]}%")

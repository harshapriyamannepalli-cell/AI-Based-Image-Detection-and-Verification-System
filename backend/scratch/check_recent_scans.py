import sys
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

db_path = BASE_DIR / "database" / "detector.db"
conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

cursor.execute("""
    SELECT id, original_filename, filename, prediction, confidence_score, created_at 
    FROM scans 
    ORDER BY id DESC 
    LIMIT 15
""")

rows = cursor.fetchall()
print("=" * 70)
print("RECENT SCANS IN SQLITE DATABASE")
print("=" * 70)
for r in rows:
    print(f"ID #{r[0]:<3} | File: {r[1]:<30} | Pred: {r[3]:<12} | Conf: {r[4]}% | Time: {r[5]}")

conn.close()

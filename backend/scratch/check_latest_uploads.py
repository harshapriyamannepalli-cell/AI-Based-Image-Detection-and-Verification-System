import sys
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image

db_path = BASE_DIR / "database" / "detector.db"
conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

cursor.execute("SELECT id, original_filename, filename, prediction, confidence_score, created_at FROM scans ORDER BY id DESC LIMIT 10")
rows = cursor.fetchall()
conn.close()

print("=" * 80)
print(f"{'ID':<4} | {'Original Filename':<35} | {'Saved File':<25} | {'Pred':<12} | {'Conf':<6}")
print("=" * 80)
for r in rows:
    print(f"#{r[0]:<3} | {r[1]:<35} | {r[2]:<25} | {r[3]:<12} | {r[4]}%")

import sys
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image
from ml.model_loader import ModelLoader
from ml.preprocessor import ImagePreprocessor

db_path = BASE_DIR / "database" / "detector.db"
conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

cursor.execute("SELECT id, original_filename, filename FROM scans WHERE id IN (38, 39)")
scans = cursor.fetchall()
conn.close()

preprocessor = ImagePreprocessor((224, 224))
model = ModelLoader().load_model()

print("=" * 70)
print("INSPECTING USER'S RECENT UPLOADS (#38 and #39)")
print("=" * 70)

for scan_id, orig_name, saved_filename in scans:
    file_path = BASE_DIR / "uploads" / saved_filename
    print(f"\n--- Scan #{scan_id}: {orig_name} ({saved_filename}) ---")
    if file_path.exists():
        with Image.open(file_path) as img:
            print(f"  Size: {img.size}, Mode: {img.mode}, Format: {img.format}")
        
        batch, meta = preprocessor.load_and_preprocess(str(file_path))
        raw_out = model.predict(batch, verbose=0)
        prob = float(raw_out[0][0])
        print(f"  Model raw Sigmoid output: {prob:.6f}")
        print(f"  Classification: {'AI_GENERATED' if prob >= 0.5 else 'REAL'}")
    else:
        print(f"  File not found at {file_path}")

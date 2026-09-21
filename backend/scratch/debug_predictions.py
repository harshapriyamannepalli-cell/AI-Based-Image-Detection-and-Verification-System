import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image
import tensorflow as tf
from ml.predictor import ImagePredictor
from ml.model_loader import ModelLoader

predictor = ImagePredictor()
model = ModelLoader().load_model()

print("=" * 60)
print("TESTING MODEL PREDICTIONS ON REAL AND AI IMAGES")
print("=" * 60)

test_dir = BASE_DIR.parent / "dataset" / "test"

print("\n--- 10 Real Images from test/REAL ---")
for p in sorted(list((test_dir / "REAL").glob("*.png")))[:10]:
    res = predictor.predict(str(p))
    print(f"File: {p.name} -> Pred: {res['prediction']:<12} | Prob: {res['raw_probability']:.6f} | Conf: {res['confidence_score']}%")

print("\n--- 10 AI Images from test/AI_GENERATED ---")
for p in sorted(list((test_dir / "AI_GENERATED").glob("*.png")))[:10]:
    res = predictor.predict(str(p))
    print(f"File: {p.name} -> Pred: {res['prediction']:<12} | Prob: {res['raw_probability']:.6f} | Conf: {res['confidence_score']}%")

# Test uploads in backend/uploads if any
uploads_dir = BASE_DIR / "uploads"
if uploads_dir.exists():
    upload_files = list(uploads_dir.glob("*.*"))
    print(f"\n--- Uploaded files in backend/uploads ({len(upload_files)} files) ---")
    for up in upload_files[-10:]:
        res = predictor.predict(str(up))
        print(f"Upload: {up.name} -> Pred: {res['prediction']:<12} | Prob: {res['raw_probability']:.6f} | Conf: {res['confidence_score']}%")

import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image
from ml.predictor import ImagePredictor
from ml.model_loader import ModelLoader

predictor = ImagePredictor()
uploads_dir = BASE_DIR / "uploads"

test_files = [
    ("scan_6eff5464b915.png", "Screenshot 124923"),
    ("scan_b7883c351752.png", "Screenshot 215034"),
    ("scan_7b53b4f9d7cc.png", "Screenshot 223320"),
    ("scan_36a8be0af5dd.png", "Handmade Poster"),
    ("scan_b1a61dabf7cf.png", "Screenshot 214904"),
]

print("=" * 80)
print("TESTING USER UPLOADED IMAGES WITH CURRENT MODEL & PREPROCESSOR")
print("=" * 80)

for fname, desc in test_files:
    fpath = uploads_dir / fname
    if fpath.exists():
        with Image.open(fpath) as im:
            print(f"\n[{desc}] File: {fname} | Size: {im.size} | Mode: {im.mode}")
        res = predictor.predict(str(fpath))
        print(f"  Prediction: {res['prediction']} | Conf: {res['confidence_score']}% | Raw Prob: {res['raw_probability']}")
    else:
        print(f"File not found: {fname}")

import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image
import tensorflow as tf
from ml.model_loader import ModelLoader

model = ModelLoader().load_model()

# Test with single vs double preprocessing
test_img_path = BASE_DIR / "uploads" / "scan_36a8be0af5dd.png" # Handmade poster (Real)
camera_img_path = BASE_DIR / "uploads" / "scan_e993a46360e5.jpg" # Real camera photo

def test_inference(img_path):
    with Image.open(img_path) as img:
        rgb = img.convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
        raw_arr = np.array(rgb, dtype=np.float32) # In [0, 255]
        
        # 1. Raw [0, 255] passed to model (model does internal preprocess_input once)
        batch_raw = np.expand_dims(raw_arr, axis=0)
        out_raw = float(model.predict(batch_raw, verbose=0)[0][0])
        
        # 2. Preprocessed [-1, 1] passed to model (model does internal preprocess_input TWICE)
        preprocessed_arr = tf.keras.applications.mobilenet_v2.preprocess_input(raw_arr.copy())
        batch_double = np.expand_dims(preprocessed_arr, axis=0)
        out_double = float(model.predict(batch_double, verbose=0)[0][0])
        
        print(f"\nImage: {Path(img_path).name}")
        print(f"  Single Preprocess (Raw [0, 255] input): Prob = {out_raw:.6f} -> {'AI_GENERATED' if out_raw >= 0.5 else 'REAL'}")
        print(f"  Double Preprocess (Preprocessed input): Prob = {out_double:.6f} -> {'AI_GENERATED' if out_double >= 0.5 else 'REAL'}")

if test_img_path.exists():
    test_inference(str(test_img_path))
if camera_img_path.exists():
    test_inference(str(camera_img_path))

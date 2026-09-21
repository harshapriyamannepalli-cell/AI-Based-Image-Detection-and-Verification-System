import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image
from ml.predictor import ImagePredictor

user_img_path = Path("C:/Users/dell1/.gemini/antigravity/brain/cf5f3794-a229-45d2-9346-06ab34b3ec25/.user_uploaded/media_1788022596908.png")

# Let's crop the actual ingested image inside the screenshot
# The ingested preview is on the left side: approx x in [50, 410], y in [290, 540]
with Image.open(user_img_path) as full_ss:
    w, h = full_ss.size
    print(f"Screenshot size: {w}x{h}")
    # Ingested preview box in 1240x1060:
    # Let's crop the cybernetic image directly
    crop_box = (int(w * 0.05), int(h * 0.28), int(w * 0.41), int(h * 0.54))
    cropped = full_ss.crop(crop_box)
    crop_save_path = BASE_DIR / "scratch" / "user_cyber_ai_sample.png"
    cropped.save(crop_save_path)
    print(f"Saved cropped AI image to {crop_save_path}")

predictor = ImagePredictor()
res = predictor.predict(str(crop_save_path))
print("\n--- Diagnostic on User's Uploaded Cybernetic AI Image ---")
print(f"Prediction: {res['prediction']}")
print(f"Confidence: {res['confidence_score']}%")
print(f"Raw Prob: {res['raw_probability']}")
print(f"CNN Raw Output: {res['cnn_raw']}")
print(f"Forensic Features: {res['forensics']}")

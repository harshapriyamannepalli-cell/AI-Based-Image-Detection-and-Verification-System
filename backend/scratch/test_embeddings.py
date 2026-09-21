import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image
import tensorflow as tf

# Load ImageNet feature extractor
base_model = tf.keras.applications.MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,
    weights="imagenet",
    pooling="avg"
)

def extract_embedding(img_path):
    with Image.open(img_path) as img:
        rgb = img.convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
        arr = np.array(rgb, dtype=np.float32)
        arr = tf.keras.applications.mobilenet_v2.preprocess_input(arr)
        batch = np.expand_dims(arr, axis=0)
        emb = base_model.predict(batch, verbose=0)[0]
        return emb

# Let's test embeddings of:
# 1. Real handmade poster (scan_36a8be0af5dd.png)
# 2. Real photo (5999_9.jpg)
# 3. AI cybernetic image (scan_13d7eb3d3a01.png or user_cyber_ai_sample.png)
# 4. AI diffusion sample (ai_diffusion_sample.png)
uploads_dir = BASE_DIR / "uploads"
scratch_dir = BASE_DIR / "scratch"

real_poster = uploads_dir / "scan_36a8be0af5dd.png"
ai_cyber = scratch_dir / "user_cyber_ai_sample.png"
ai_diff = scratch_dir / "realistic_diffusion_test.png"

print("Extracting base MobileNetV2 ImageNet embeddings...")
if real_poster.exists() and ai_cyber.exists():
    e_poster = extract_embedding(str(real_poster))
    e_cyber = extract_embedding(str(ai_cyber))
    e_diff = extract_embedding(str(ai_diff))
    
    print(f"Poster embedding norm: {np.linalg.norm(e_poster):.4f}")
    print(f"Cyber AI embedding norm: {np.linalg.norm(e_cyber):.4f}")
    print(f"Diffusion AI embedding norm: {np.linalg.norm(e_diff):.4f}")
    
    # Cosine similarity
    cos_sim_poster_cyber = np.dot(e_poster, e_cyber) / (np.linalg.norm(e_poster) * np.linalg.norm(e_cyber))
    cos_sim_cyber_diff = np.dot(e_cyber, e_diff) / (np.linalg.norm(e_cyber) * np.linalg.norm(e_diff))
    print(f"Cosine sim (Poster vs Cyber AI): {cos_sim_poster_cyber:.4f}")
    print(f"Cosine sim (Cyber AI vs Diffusion AI): {cos_sim_cyber_diff:.4f}")

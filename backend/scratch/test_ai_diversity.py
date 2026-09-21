import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ml.predictor import ImagePredictor

def create_realistic_diffusion_ai_sample():
    """
    Simulates modern diffusion model outputs (e.g. Midjourney / Stable Diffusion):
    Natural subjects (portraits, landscapes) with subtle diffusion smoothing,
    hyper-realistic contrast, slight symmetry anomalies, but natural palettes.
    """
    # Realistic subject: Landscape / portrait with natural colors
    img = Image.new("RGB", (224, 224), color=(120, 160, 200))
    draw = ImageDraw.Draw(img)
    
    # Natural hills / horizon
    draw.polygon([(0, 140), (80, 100), (160, 130), (224, 90), (224, 224), (0, 224)], fill=(45, 85, 45))
    draw.polygon([(0, 170), (120, 140), (224, 180), (224, 224), (0, 224)], fill=(30, 60, 30))
    
    # Diffusion characteristics: High saturation + soft surface + subtle unnatural sharpness
    img = img.filter(ImageFilter.SMOOTH_MORE)
    img = img.filter(ImageFilter.UnsharpMask(radius=3, percent=180))
    
    return img

def run_diversity_test():
    predictor = ImagePredictor()
    
    # Create realistic AI sample
    diff_sample = create_realistic_diffusion_ai_sample()
    scratch_dir = BASE_DIR / "scratch"
    sample_path = scratch_dir / "realistic_diffusion_test.png"
    diff_sample.save(sample_path)
    
    res = predictor.predict(str(sample_path))
    print(f"Realistic Diffusion Sample: Pred = {res['prediction']}, Prob = {res['raw_probability']}, Conf = {res['confidence_score']}%")

if __name__ == "__main__":
    run_diversity_test()

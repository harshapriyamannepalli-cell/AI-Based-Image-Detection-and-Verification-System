import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image

f1 = BASE_DIR / "uploads" / "scan_6eff5464b915.png"
f2 = BASE_DIR / "uploads" / "scan_b7883c351752.png"

with Image.open(f1) as im1:
    print(f"Image 1 ({f1.name}): Size {im1.size}, Mode {im1.mode}")

with Image.open(f2) as im2:
    print(f"Image 2 ({f2.name}): Size {im2.size}, Mode {im2.mode}")

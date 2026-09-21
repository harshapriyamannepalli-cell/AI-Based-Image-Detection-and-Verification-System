import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image

f1 = BASE_DIR / "uploads" / "scan_e993a46360e5.jpg"
f2 = BASE_DIR / "uploads" / "scan_b1a61dabf7cf.png"

if f1.exists():
    with Image.open(f1) as im:
        print(f"File 1: {f1.name} | Size: {im.size} | Mode: {im.mode}")
        arr = np.array(im.convert("RGB"))
        print(f"  Min: {arr.min()}, Max: {arr.max()}, Mean: {arr.mean():.2f}, Std: {arr.std():.2f}")

if f2.exists():
    with Image.open(f2) as im:
        print(f"File 2: {f2.name} | Size: {im.size} | Mode: {im.mode}")
        arr = np.array(im.convert("RGB"))
        print(f"  Min: {arr.min()}, Max: {arr.max()}, Mean: {arr.mean():.2f}, Std: {arr.std():.2f}")

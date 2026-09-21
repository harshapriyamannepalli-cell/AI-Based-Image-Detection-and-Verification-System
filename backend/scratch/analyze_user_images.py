import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image
import matplotlib.pyplot as plt

img1_path = BASE_DIR / "uploads" / "scan_36a8be0af5dd.png"
img2_path = BASE_DIR / "uploads" / "scan_b1a61dabf7cf.png"

with Image.open(img1_path) as img1:
    print(f"Image 1: {img1.size}, Mode: {img1.mode}")
    arr1 = np.array(img1.convert("RGB"))
    print(f"  Mean RGB: {arr1.mean(axis=(0,1))}, Std RGB: {arr1.std(axis=(0,1))}")

with Image.open(img2_path) as img2:
    print(f"Image 2: {img2.size}, Mode: {img2.mode}")
    arr2 = np.array(img2.convert("RGB"))
    print(f"  Mean RGB: {arr2.mean(axis=(0,1))}, Std RGB: {arr2.std(axis=(0,1))}")

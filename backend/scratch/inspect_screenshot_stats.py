import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image

uploads_dir = BASE_DIR / "uploads"

files = ["scan_6eff5464b915.png", "scan_b7883c351752.png", "scan_7b53b4f9d7cc.png", "scan_b1a61dabf7cf.png"]

for f in files:
    fpath = uploads_dir / f
    if fpath.exists():
        with Image.open(fpath) as im:
            rgb = im.convert("RGB")
            arr = np.array(rgb)
            print(f"File: {f} | Size: {im.size} | Mode: {im.mode}")
            print(f"  RGB means: R={arr[:,:,0].mean():.1f}, G={arr[:,:,1].mean():.1f}, B={arr[:,:,2].mean():.1f}")
            print(f"  RGB stds:  R={arr[:,:,0].std():.1f}, G={arr[:,:,1].std():.1f}, B={arr[:,:,2].std():.1f}")
            print(f"  Unique colors (approx): {len(np.unique(arr.reshape(-1, 3), axis=0))}")

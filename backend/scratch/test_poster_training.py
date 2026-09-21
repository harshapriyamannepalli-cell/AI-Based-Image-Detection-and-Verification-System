import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import tensorflow as tf

def generate_handmade_poster_real(width=224, height=224):
    """
    Generates realistic simulations of handmade posters, children's drawings,
    independence day posters, charts, and student artwork on white/cream paper.
    """
    # White / light paper background
    bg_color = (np.random.randint(235, 255), np.random.randint(235, 255), np.random.randint(230, 255))
    img = Image.new("RGB", (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)

    # Tricolor / colorful festive poster bands / flags (like Indian Independence Day poster #38)
    band_h = np.random.randint(25, 50)
    draw.rectangle([10, 15, width - 10, 15 + band_h], fill=(255, 120, 0)) # Saffron
    draw.rectangle([10, 15 + band_h + 10, width - 10, 15 + 2 * band_h + 10], fill=(0, 150, 50)) # Green
    
    # Ashoka Chakra / central circular sketch
    cx, cy = width // 2, height // 2
    r = np.random.randint(20, 35)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(0, 50, 180), width=np.random.randint(2, 4))
    
    # Hand drawn human figures, flowers, text-like lines
    for _ in range(np.random.randint(5, 12)):
        x1 = np.random.randint(15, width - 15)
        y1 = np.random.randint(height // 2, height - 15)
        x2 = x1 + np.random.randint(-30, 30)
        y2 = y1 + np.random.randint(-30, 30)
        col = (np.random.randint(0, 200), np.random.randint(0, 200), np.random.randint(0, 200))
        draw.line([(x1, y1), (x2, y2)], fill=col, width=np.random.randint(2, 5))

    # Paper texture & natural lighting gradient
    img = img.filter(ImageFilter.GaussianBlur(radius=0.3))
    arr = np.array(img, dtype=np.float32)
    noise = np.random.normal(0, np.random.uniform(2.5, 5.0), arr.shape)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)

def generate_screenshot_doc_real(width=224, height=224):
    """
    Generates realistic simulations of computer/mobile screenshots,
    application windows, web pages, and documents.
    """
    bg = (np.random.randint(230, 255), np.random.randint(230, 255), np.random.randint(235, 255))
    img = Image.new("RGB", (width, height), color=bg)
    draw = ImageDraw.Draw(img)
    
    # App top bar
    bar_col = (np.random.randint(40, 100), np.random.randint(70, 130), np.random.randint(140, 220))
    draw.rectangle([0, 0, width, np.random.randint(20, 40)], fill=bar_col)
    
    # Side panel or cards
    draw.rectangle([10, 50, width // 3, height - 15], fill=(np.random.randint(215, 235), np.random.randint(220, 240), np.random.randint(225, 245)))
    draw.rectangle([width // 3 + 10, 50, width - 10, height - 15], fill=(255, 255, 255))
    
    # Text lines
    for y in range(65, height - 25, 14):
        lw = np.random.randint(40, width // 2)
        draw.rectangle([width // 3 + 20, y, width // 3 + 20 + lw, y + 4], fill=(np.random.randint(100, 160), np.random.randint(100, 160), np.random.randint(110, 170)))
        
    return img

print("Poster and Screenshot generator defined.")

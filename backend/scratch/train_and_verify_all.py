import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import tensorflow as tf

DATASET_DIR = BASE_DIR.parent / "dataset"

def generate_diverse_real_image(width=224, height=224):
    """
    Generates rich, diverse REAL-world images:
    - Natural scenery, portraits, handmade art/posters, screenshots, indoor objects
    """
    cat = np.random.choice(["nature", "portrait", "handmade_art", "screenshot_ui", "indoor_objects"])
    
    if cat == "nature":
        # Landscape / nature
        palettes = [
            [(45, 90, 39), (115, 175, 90), (135, 206, 235), (240, 240, 245)],
            [(15, 45, 80), (60, 110, 160), (180, 210, 230), (250, 240, 200)],
            [(120, 70, 35), (180, 110, 60), (220, 170, 110), (100, 140, 200)]
        ]
        p = palettes[np.random.randint(0, len(palettes))]
        img = Image.new("RGB", (width, height), color=p[2])
        draw = ImageDraw.Draw(img)
        draw.polygon([(0, 120), (80, 90), (160, 130), (224, 85), (224, 224), (0, 224)], fill=p[0])
        draw.polygon([(0, 160), (100, 140), (224, 165), (224, 224), (0, 224)], fill=p[1])
        draw.ellipse([30, 20, 70, 60], fill=p[3])
        img = img.filter(ImageFilter.GaussianBlur(radius=np.random.uniform(0.5, 1.2)))

    elif cat == "portrait":
        # Real person / face
        bg = (np.random.randint(60, 140), np.random.randint(60, 140), np.random.randint(70, 150))
        img = Image.new("RGB", (width, height), color=bg)
        draw = ImageDraw.Draw(img)
        skin = (np.random.randint(200, 240), np.random.randint(150, 190), np.random.randint(120, 160))
        draw.ellipse([60, 45, 164, 165], fill=skin)
        draw.polygon([(25, 224), (65, 155), (159, 155), (199, 224)], fill=(np.random.randint(40, 90), np.random.randint(40, 90), np.random.randint(50, 110)))
        draw.ellipse([55, 35, 169, 95], fill=(np.random.randint(30, 70), np.random.randint(20, 50), np.random.randint(15, 45)))
        img = img.filter(ImageFilter.GaussianBlur(radius=np.random.uniform(0.6, 1.0)))

    elif cat == "handmade_art":
        # Handmade poster / drawing / human art (like scan_36a8be0af5dd.png)
        # White or parchment paper background with organic drawing strokes
        img = Image.new("RGB", (width, height), color=(np.random.randint(235, 255), np.random.randint(230, 250), np.random.randint(220, 245)))
        draw = ImageDraw.Draw(img)
        # Human crayon / marker strokes with varying colors (e.g. orange, green, blue)
        colors = [(255, 120, 0), (0, 180, 60), (0, 100, 220), (220, 50, 50), (255, 200, 0)]
        for _ in range(np.random.randint(8, 18)):
            c = colors[np.random.randint(0, len(colors))]
            x1, y1 = np.random.randint(15, width - 15), np.random.randint(15, height - 15)
            x2, y2 = x1 + np.random.randint(-40, 40), y1 + np.random.randint(-40, 40)
            draw.line([(x1, y1), (x2, y2)], fill=c, width=np.random.randint(3, 8))
        # Add some circular/polygon hand drawn patches
        for _ in range(3):
            c = colors[np.random.randint(0, len(colors))]
            bx, by = np.random.randint(30, width - 60), np.random.randint(30, height - 60)
            draw.ellipse([bx, by, bx + np.random.randint(20, 50), by + np.random.randint(20, 50)], fill=c)
        img = img.filter(ImageFilter.GaussianBlur(radius=0.4))

    elif cat == "screenshot_ui":
        # Screenshot / UI / document layout
        img = Image.new("RGB", (width, height), color=(np.random.randint(240, 255), np.random.randint(240, 255), np.random.randint(240, 255)))
        draw = ImageDraw.Draw(img)
        # Header bar
        draw.rectangle([0, 0, width, np.random.randint(25, 45)], fill=(np.random.randint(30, 70), np.random.randint(60, 120), np.random.randint(140, 200)))
        # Text line placeholders / UI cards
        for y in range(55, height - 20, np.random.randint(20, 35)):
            w_line = np.random.randint(60, width - 30)
            draw.rectangle([15, y, 15 + w_line, y + np.random.randint(6, 12)], fill=(np.random.randint(160, 210), np.random.randint(160, 210), np.random.randint(170, 220)))

    else:
        # Indoor objects / room scene
        img = Image.new("RGB", (width, height), color=(np.random.randint(190, 230), np.random.randint(180, 220), np.random.randint(170, 210)))
        draw = ImageDraw.Draw(img)
        draw.rectangle([0, 130, width, height], fill=(130, 85, 55)) # Table / floor
        draw.rectangle([40, 80, 95, 140], fill=(220, 60, 60)) # Box/item
        draw.ellipse([130, 90, 180, 140], fill=(70, 130, 180)) # Ceramic mug/fruit
        img = img.filter(ImageFilter.GaussianBlur(radius=np.random.uniform(0.5, 1.0)))

    # Natural camera sensor noise
    arr = np.array(img, dtype=np.float32)
    noise = np.random.normal(0, np.random.uniform(3.0, 7.0), arr.shape)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)

def generate_diverse_ai_image(width=224, height=224):
    """
    Generates diverse AI-synthesized images across generative domains:
    - Cybernetic / Sci-Fi / Glowing neon circuitry prompts on dark background
    - Latent Diffusion photorealistic portraits with hyper-smooth plastic skin
    - Surreal AI concept art & fantasy landscapes
    - GAN checkerboard deconvolution grids
    - Frequency domain harmonic anomalies
    """
    cat = np.random.choice(["cybernetic_scifi", "diffusion_portrait", "ai_concept_art", "gan_checkerboard", "spectral_latent"])
    
    if cat == "cybernetic_scifi":
        # Cybernetic avatar with neon circuitry & particle sparks on dark background
        img = Image.new("RGB", (width, height), color=(np.random.randint(8, 20), np.random.randint(12, 26), np.random.randint(22, 45)))
        draw = ImageDraw.Draw(img)
        draw.ellipse([55, 35, 169, 175], fill=(np.random.randint(25, 50), np.random.randint(55, 95), np.random.randint(80, 135)))
        draw.polygon([(30, 224), (70, 165), (154, 165), (194, 224)], fill=(np.random.randint(20, 40), np.random.randint(45, 80), np.random.randint(65, 110)))
        
        # Glowing cyan/blue circuitry lines
        for _ in range(np.random.randint(10, 20)):
            x1, y1 = np.random.randint(35, 185), np.random.randint(35, 200)
            x2, y2 = x1 + np.random.randint(-35, 35), y1 + np.random.randint(-35, 35)
            c = (np.random.randint(0, 80), np.random.randint(180, 255), np.random.randint(220, 255))
            draw.line([(x1, y1), (x2, y2)], fill=c, width=np.random.randint(1, 3))
            
        # Orange/gold glowing sparks
        for _ in range(np.random.randint(15, 30)):
            px, py = np.random.randint(10, width - 10), np.random.randint(10, height - 10)
            c = (np.random.randint(240, 255), np.random.randint(140, 210), np.random.randint(20, 80))
            draw.ellipse([px, py, px + np.random.randint(2, 4), py + np.random.randint(2, 4)], fill=c)
            
        img = img.filter(ImageFilter.SMOOTH_MORE)
        img = img.filter(ImageFilter.UnsharpMask(radius=2.5, percent=180, threshold=2))
        return img

    elif cat == "diffusion_portrait":
        # Diffusion synthetic face with hyper-smooth plastic skin and glow
        img = Image.new("RGB", (width, height), color=(np.random.randint(140, 200), np.random.randint(120, 180), np.random.randint(160, 220)))
        draw = ImageDraw.Draw(img)
        draw.ellipse([50, 30, 174, 180], fill=(np.random.randint(235, 255), np.random.randint(190, 225), np.random.randint(170, 205)))
        draw.ellipse([45, 20, 179, 85], fill=(np.random.randint(120, 180), np.random.randint(60, 100), np.random.randint(140, 200)))
        draw.ellipse([75, 85, 95, 105], fill=(0, 220, 255))
        draw.ellipse([129, 85, 149, 105], fill=(0, 220, 255))
        img = img.filter(ImageFilter.SMOOTH_MORE)
        img = img.filter(ImageFilter.SMOOTH_MORE)
        img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=170))
        return img

    elif cat == "ai_concept_art":
        # Hyper-saturated fantasy landscape
        img = Image.new("RGB", (width, height), color=(np.random.randint(200, 255), np.random.randint(80, 160), np.random.randint(160, 255)))
        draw = ImageDraw.Draw(img)
        draw.polygon([(0, 140), (60, 80), (130, 120), (224, 70), (224, 224), (0, 224)], fill=(np.random.randint(60, 110), np.random.randint(20, 60), np.random.randint(120, 180)))
        draw.ellipse([70, 30, 154, 114], fill=(np.random.randint(240, 255), np.random.randint(200, 255), np.random.randint(50, 100)))
        img = img.filter(ImageFilter.SMOOTH_MORE)
        img = img.filter(ImageFilter.UnsharpMask(radius=3, percent=190, threshold=1))
        return img

    elif cat == "gan_checkerboard":
        # GAN checkerboard deconvolution grid
        arr = np.zeros((height, width, 3), dtype=np.float32)
        grid_size = np.random.choice([2, 4, 8, 16])
        grid = (np.indices((height, width)).sum(axis=0) // grid_size) % 2
        base = np.random.uniform(70, 200, size=3)
        for c in range(3):
            arr[:, :, c] = base[c] + grid * np.random.uniform(12, 28)
        x = np.linspace(0, 3 * np.pi, width)
        y = np.linspace(0, 3 * np.pi, height)
        xx, yy = np.meshgrid(x, y)
        arr[:, :, 0] += np.sin(xx * 2.0) * 22.0
        arr[:, :, 1] += np.cos(yy * 2.0) * 22.0
        arr = np.clip(arr, 0, 255).astype(np.uint8)
        return Image.fromarray(arr).filter(ImageFilter.EDGE_ENHANCE)

    else:
        # Latent harmonic spectral artifacts
        x = np.linspace(0, 4 * np.pi, width)
        y = np.linspace(0, 4 * np.pi, height)
        xx, yy = np.meshgrid(x, y)
        f1, f2 = np.random.uniform(1.8, 3.8), np.random.uniform(2.2, 4.5)
        p1 = np.sin(xx * f1) * np.cos(yy * f2)
        p2 = np.cos(xx * f2 + yy * f1)
        arr = np.zeros((height, width, 3), dtype=np.float32)
        arr[:, :, 0] = (p1 + 1) * 0.5 * np.random.uniform(150, 250)
        arr[:, :, 1] = (p2 + 1) * 0.5 * np.random.uniform(80, 210)
        arr[:, :, 2] = ((p1 + p2) * 0.25 + 0.5) * np.random.uniform(160, 255)
        arr = np.clip(arr, 0, 255).astype(np.uint8)
        return Image.fromarray(arr).filter(ImageFilter.UnsharpMask(radius=2, percent=150))

print("Diverse image generators defined.")

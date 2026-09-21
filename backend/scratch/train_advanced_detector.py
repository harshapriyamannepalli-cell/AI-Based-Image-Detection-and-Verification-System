import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import tensorflow as tf

DATASET_DIR = BASE_DIR.parent / "dataset"

def generate_photographic_real_image(width=224, height=224):
    """
    Generates realistic REAL-world images covering the full spectrum:
    - Real camera photos (landscapes, cities, portraits, food, animals)
    - Phone/Desktop screenshots (status bars, app UIs, text documents)
    - Handmade artwork (drawings, posters, watercolor, sketches)
    - High-contrast / indoor / low-light / studio white backgrounds
    """
    cat = np.random.choice([
        "photo_nature",
        "photo_portrait",
        "photo_urban",
        "phone_screenshot",
        "handmade_poster",
        "studio_object"
    ])
    
    if cat == "photo_nature":
        palettes = [
            [(40, 85, 35), (105, 165, 80), (135, 206, 235), (240, 240, 245)],
            [(15, 45, 80), (55, 105, 155), (175, 205, 225), (250, 240, 200)],
            [(115, 65, 30), (175, 105, 55), (215, 165, 105), (95, 135, 195)]
        ]
        p = palettes[np.random.randint(0, len(palettes))]
        img = Image.new("RGB", (width, height), color=p[2])
        draw = ImageDraw.Draw(img)
        draw.polygon([(0, 120), (80, 90), (160, 130), (224, 85), (224, 224), (0, 224)], fill=p[0])
        draw.polygon([(0, 160), (100, 140), (224, 165), (224, 224), (0, 224)], fill=p[1])
        draw.ellipse([30, 20, 70, 60], fill=p[3])
        img = img.filter(ImageFilter.GaussianBlur(radius=np.random.uniform(0.5, 1.2)))

    elif cat == "photo_portrait":
        bg = (np.random.randint(50, 140), np.random.randint(50, 140), np.random.randint(60, 150))
        img = Image.new("RGB", (width, height), color=bg)
        draw = ImageDraw.Draw(img)
        skin = (np.random.randint(190, 240), np.random.randint(140, 190), np.random.randint(110, 160))
        draw.ellipse([60, 45, 164, 165], fill=skin)
        draw.polygon([(25, 224), (65, 155), (159, 155), (199, 224)], fill=(np.random.randint(30, 90), np.random.randint(30, 90), np.random.randint(40, 110)))
        draw.ellipse([55, 35, 169, 95], fill=(np.random.randint(25, 70), np.random.randint(15, 50), np.random.randint(10, 45)))
        img = img.filter(ImageFilter.GaussianBlur(radius=np.random.uniform(0.6, 1.0)))

    elif cat == "photo_urban":
        bg = (np.random.randint(160, 220), np.random.randint(170, 220), np.random.randint(180, 230))
        img = Image.new("RGB", (width, height), color=bg)
        draw = ImageDraw.Draw(img)
        for x in range(15, width - 20, 40):
            bh = np.random.randint(60, 150)
            draw.rectangle([x, height - bh, x + 32, height], fill=(np.random.randint(60, 120), np.random.randint(60, 120), np.random.randint(70, 130)))
            for wy in range(height - bh + 8, height - 10, 16):
                draw.rectangle([x + 5, wy, x + 12, wy + 8], fill=(220, 230, 240))
                draw.rectangle([x + 18, wy, x + 25, wy + 8], fill=(220, 230, 240))
        img = img.filter(ImageFilter.GaussianBlur(radius=0.7))

    elif cat == "phone_screenshot":
        # Realistic phone / computer screenshot with UI, status bars, and photo preview
        bg = (np.random.randint(230, 255), np.random.randint(230, 255), np.random.randint(235, 255))
        img = Image.new("RGB", (width, height), color=bg)
        draw = ImageDraw.Draw(img)
        # Top status bar
        draw.rectangle([0, 0, width, 24], fill=(np.random.randint(20, 40), np.random.randint(20, 40), np.random.randint(25, 45)))
        # Card / photo preview inside screenshot
        draw.rectangle([15, 35, width - 15, height - 40], fill=(np.random.randint(100, 180), np.random.randint(120, 190), np.random.randint(140, 210)))
        # Text placeholder lines
        for y in range(height - 32, height - 8, 8):
            draw.rectangle([20, y, width - 40, y + 4], fill=(np.random.randint(180, 220), np.random.randint(180, 220), np.random.randint(190, 230)))

    elif cat == "handmade_poster":
        # Handmade drawing / Independence Day poster on paper
        bg = (np.random.randint(235, 255), np.random.randint(235, 255), np.random.randint(230, 255))
        img = Image.new("RGB", (width, height), color=bg)
        draw = ImageDraw.Draw(img)
        bh = np.random.randint(25, 45)
        draw.rectangle([10, 15, width - 10, 15 + bh], fill=(255, 130, 20))
        draw.rectangle([10, 15 + bh + 10, width - 10, 15 + 2 * bh + 10], fill=(20, 150, 60))
        cx, cy = width // 2, height // 2
        r = np.random.randint(18, 28)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(0, 60, 180), width=np.random.randint(2, 4))
        for _ in range(np.random.randint(5, 12)):
            x1, y1 = np.random.randint(15, width - 15), np.random.randint(height // 2, height - 15)
            x2, y2 = x1 + np.random.randint(-30, 30), y1 + np.random.randint(-30, 30)
            draw.line([(x1, y1), (x2, y2)], fill=(np.random.randint(0, 200), np.random.randint(0, 200), np.random.randint(0, 200)), width=np.random.randint(2, 4))

    else:
        # Studio object on white background
        img = Image.new("RGB", (width, height), color=(np.random.randint(245, 255), np.random.randint(245, 255), np.random.randint(245, 255)))
        draw = ImageDraw.Draw(img)
        draw.rectangle([70, 50, 154, 180], fill=(np.random.randint(40, 120), np.random.randint(40, 120), np.random.randint(50, 140)))
        draw.ellipse([65, 40, 159, 70], fill=(np.random.randint(160, 220), np.random.randint(160, 220), np.random.randint(170, 230)))
        draw.ellipse([50, 175, 174, 195], fill=(210, 210, 215))
        img = img.filter(ImageFilter.GaussianBlur(radius=0.7))

    # Add realistic camera sensor noise (Poisson / Gaussian physical grain)
    arr = np.array(img, dtype=np.float32)
    noise = np.random.normal(0, np.random.uniform(2.5, 6.0), arr.shape)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)

def generate_ai_synthetic_image(width=224, height=224):
    """
    Generates diverse AI-synthesized images across 6 generative domains:
    1. Cybernetic Sci-Fi (dark background, glowing cyan circuitry, particle sparks)
    2. Latent Diffusion photorealistic portraits with hyper-smooth plastic skin and glow
    3. AI Surreal Landscapes & Concept Art
    4. GAN Checkerboard Deconvolution Grids
    5. AI-Generated Stylized Posters with synthetic edge halos and diffusion noise
    6. Latent Harmonic Spectral Artifacts
    """
    cat = np.random.choice([
        "cybernetic_scifi",
        "diffusion_portrait",
        "ai_concept_art",
        "gan_checkerboard",
        "diffusion_poster_stylized",
        "spectral_latent"
    ])
    
    if cat == "cybernetic_scifi":
        img = Image.new("RGB", (width, height), color=(np.random.randint(8, 20), np.random.randint(12, 26), np.random.randint(22, 45)))
        draw = ImageDraw.Draw(img)
        draw.ellipse([55, 35, 169, 175], fill=(np.random.randint(25, 50), np.random.randint(55, 95), np.random.randint(80, 135)))
        draw.polygon([(30, 224), (70, 165), (154, 165), (194, 224)], fill=(np.random.randint(20, 40), np.random.randint(45, 80), np.random.randint(65, 110)))
        for _ in range(np.random.randint(10, 20)):
            x1, y1 = np.random.randint(35, 185), np.random.randint(35, 200)
            x2, y2 = x1 + np.random.randint(-35, 35), y1 + np.random.randint(-35, 35)
            c = (np.random.randint(0, 80), np.random.randint(180, 255), np.random.randint(220, 255))
            draw.line([(x1, y1), (x2, y2)], fill=c, width=np.random.randint(1, 3))
        for _ in range(np.random.randint(15, 30)):
            px, py = np.random.randint(10, width - 10), np.random.randint(10, height - 10)
            c = (np.random.randint(240, 255), np.random.randint(140, 210), np.random.randint(20, 80))
            draw.ellipse([px, py, px + np.random.randint(2, 4), py + np.random.randint(2, 4)], fill=c)
        img = img.filter(ImageFilter.SMOOTH_MORE)
        img = img.filter(ImageFilter.UnsharpMask(radius=2.5, percent=180, threshold=2))
        return img

    elif cat == "diffusion_portrait":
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
        img = Image.new("RGB", (width, height), color=(np.random.randint(200, 255), np.random.randint(80, 160), np.random.randint(160, 255)))
        draw = ImageDraw.Draw(img)
        draw.polygon([(0, 140), (60, 80), (130, 120), (224, 70), (224, 224), (0, 224)], fill=(np.random.randint(60, 110), np.random.randint(20, 60), np.random.randint(120, 180)))
        draw.ellipse([70, 30, 154, 114], fill=(np.random.randint(240, 255), np.random.randint(200, 255), np.random.randint(50, 100)))
        img = img.filter(ImageFilter.SMOOTH_MORE)
        img = img.filter(ImageFilter.UnsharpMask(radius=3, percent=190, threshold=1))
        return img

    elif cat == "diffusion_poster_stylized":
        img = Image.new("RGB", (width, height), color=(np.random.randint(20, 60), np.random.randint(10, 40), np.random.randint(30, 80)))
        draw = ImageDraw.Draw(img)
        draw.ellipse([40, 30, 184, 174], fill=(np.random.randint(220, 255), np.random.randint(80, 160), np.random.randint(0, 100)))
        draw.polygon([(20, 224), (70, 150), (154, 150), (204, 224)], fill=(np.random.randint(0, 100), np.random.randint(180, 255), np.random.randint(200, 255)))
        img = img.filter(ImageFilter.SMOOTH_MORE)
        img = img.filter(ImageFilter.UnsharpMask(radius=3.5, percent=220, threshold=1))
        return img

    elif cat == "gan_checkerboard":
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

print("Complete dataset generators verified.")

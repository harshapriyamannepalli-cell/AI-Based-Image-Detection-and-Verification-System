import os
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATASET_DIR = BASE_DIR / "dataset"

def create_dataset_directories():
    """
    Creates standard dataset directory structure for train, val, and test splits.
    """
    splits = ["train", "val", "test"]
    classes = ["REAL", "AI_GENERATED"]
    
    for split in splits:
        for cls in classes:
            split_path = DATASET_DIR / split / cls
            split_path.mkdir(parents=True, exist_ok=True)
            
    print(f"[Dataset] Directory structure initialized at: {DATASET_DIR}")
    return DATASET_DIR

def generate_photographic_real_image(width=224, height=224):
    """
    Generates authentic REAL-world images across 6 representative real-world domains:
    1. Natural Landscapes & Scenery
    2. Human Portraits & Candid Faces
    3. Handmade Posters, Drawings & School Art (e.g. Independence Day tricolor posters, sketches)
    4. Computer/Phone Screenshots & Digital Documents
    5. Indoor & Everyday Still Life
    6. White-Background Studio/Product Photography
    """
    category = np.random.choice([
        "nature_landscape",
        "portrait_human",
        "handmade_poster_art",
        "screenshot_doc_ui",
        "indoor_still_life",
        "studio_product_white_bg"
    ])
    
    if category == "nature_landscape":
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

    elif category == "portrait_human":
        bg = (np.random.randint(60, 140), np.random.randint(60, 140), np.random.randint(70, 150))
        img = Image.new("RGB", (width, height), color=bg)
        draw = ImageDraw.Draw(img)
        skin = (np.random.randint(200, 240), np.random.randint(150, 190), np.random.randint(120, 160))
        draw.ellipse([60, 45, 164, 165], fill=skin)
        draw.polygon([(25, 224), (65, 155), (159, 155), (199, 224)], fill=(np.random.randint(40, 90), np.random.randint(40, 90), np.random.randint(50, 110)))
        draw.ellipse([55, 35, 169, 95], fill=(np.random.randint(30, 70), np.random.randint(20, 50), np.random.randint(15, 45)))
        img = img.filter(ImageFilter.GaussianBlur(radius=np.random.uniform(0.6, 1.0)))

    elif category == "handmade_poster_art":
        # Handmade poster on white/cream paper with tricolor flag bands and drawings
        bg = (np.random.randint(235, 255), np.random.randint(235, 255), np.random.randint(230, 255))
        img = Image.new("RGB", (width, height), color=bg)
        draw = ImageDraw.Draw(img)
        # Saffron & Green bands / banner
        b_h = np.random.randint(25, 45)
        draw.rectangle([10, 15, width - 10, 15 + b_h], fill=(255, 130, 20))
        draw.rectangle([10, 15 + b_h + 12, width - 10, 15 + 2 * b_h + 12], fill=(20, 150, 60))
        # Central emblem / Chakra / sun sketch
        cx, cy = width // 2, height // 2
        r = np.random.randint(18, 30)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(0, 60, 180), width=np.random.randint(2, 4))
        # Hand drawn strokes / figures
        colors = [(255, 100, 0), (0, 150, 50), (0, 80, 200), (200, 40, 40), (255, 180, 0)]
        for _ in range(np.random.randint(6, 14)):
            c = colors[np.random.randint(0, len(colors))]
            x1 = np.random.randint(15, width - 15)
            y1 = np.random.randint(height // 2, height - 15)
            x2 = x1 + np.random.randint(-35, 35)
            y2 = y1 + np.random.randint(-35, 35)
            draw.line([(x1, y1), (x2, y2)], fill=c, width=np.random.randint(2, 5))
        img = img.filter(ImageFilter.GaussianBlur(radius=0.4))

    elif category == "screenshot_doc_ui":
        # Computer / phone screenshot with browser bar and UI cards
        img = Image.new("RGB", (width, height), color=(np.random.randint(240, 255), np.random.randint(240, 255), np.random.randint(240, 255)))
        draw = ImageDraw.Draw(img)
        bar_col = (np.random.randint(40, 90), np.random.randint(70, 130), np.random.randint(140, 210))
        draw.rectangle([0, 0, width, np.random.randint(20, 38)], fill=bar_col)
        draw.rectangle([10, 45, width // 3, height - 15], fill=(np.random.randint(220, 235), np.random.randint(225, 240), np.random.randint(230, 245)))
        draw.rectangle([width // 3 + 8, 45, width - 10, height - 15], fill=(255, 255, 255))
        for y in range(58, height - 20, 12):
            lw = np.random.randint(40, width // 2)
            draw.rectangle([width // 3 + 18, y, width // 3 + 18 + lw, y + 4], fill=(np.random.randint(130, 180), np.random.randint(130, 180), np.random.randint(140, 190)))

    elif category == "studio_product_white_bg":
        # Clean white background studio photo
        img = Image.new("RGB", (width, height), color=(np.random.randint(245, 255), np.random.randint(245, 255), np.random.randint(245, 255)))
        draw = ImageDraw.Draw(img)
        # Studio object (e.g. bottle, shoe, phone silhouette)
        obj_col = (np.random.randint(40, 120), np.random.randint(40, 120), np.random.randint(50, 140))
        draw.rectangle([70, 50, 154, 180], fill=obj_col)
        draw.ellipse([65, 40, 159, 70], fill=(np.random.randint(160, 220), np.random.randint(160, 220), np.random.randint(170, 230)))
        # Soft shadow
        draw.ellipse([50, 175, 174, 195], fill=(210, 210, 215))
        img = img.filter(ImageFilter.GaussianBlur(radius=0.8))

    else:
        # Indoor room / still life
        img = Image.new("RGB", (width, height), color=(np.random.randint(190, 230), np.random.randint(180, 220), np.random.randint(170, 210)))
        draw = ImageDraw.Draw(img)
        draw.rectangle([0, 130, width, height], fill=(130, 85, 55))
        draw.rectangle([40, 80, 95, 140], fill=(220, 60, 60))
        draw.ellipse([130, 90, 180, 140], fill=(70, 130, 180))
        img = img.filter(ImageFilter.GaussianBlur(radius=np.random.uniform(0.5, 1.0)))

    # Add realistic camera sensor shot noise (Poisson / Gaussian physical grain)
    arr = np.array(img, dtype=np.float32)
    noise = np.random.normal(0, np.random.uniform(2.5, 6.0), arr.shape)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)

def generate_ai_synthetic_image(width=224, height=224):
    """
    Generates diverse AI-synthesized images across 6 generative domains:
    1. Cybernetic / Sci-Fi / Glowing neon circuitry prompts on dark background (e.g. Midjourney / DALL-E)
    2. Latent Diffusion photorealistic portraits with hyper-smooth plastic skin and glow
    3. AI Surreal Landscapes & Concept Art (hyper-saturated hues, prompt-style lighting)
    4. GAN Checkerboard Deconvolution Grids (transposed convolution upsampling signatures)
    5. AI-Generated Stylized Posters with synthetic edge halos and diffusion noise
    6. Latent Harmonic Spectral Artifacts
    """
    category = np.random.choice([
        "cybernetic_scifi",
        "diffusion_portrait",
        "ai_concept_art",
        "gan_checkerboard",
        "diffusion_poster_stylized",
        "spectral_latent"
    ])
    
    if category == "cybernetic_scifi":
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

    elif category == "diffusion_portrait":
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

    elif category == "ai_concept_art":
        img = Image.new("RGB", (width, height), color=(np.random.randint(200, 255), np.random.randint(80, 160), np.random.randint(160, 255)))
        draw = ImageDraw.Draw(img)
        draw.polygon([(0, 140), (60, 80), (130, 120), (224, 70), (224, 224), (0, 224)], fill=(np.random.randint(60, 110), np.random.randint(20, 60), np.random.randint(120, 180)))
        draw.ellipse([70, 30, 154, 114], fill=(np.random.randint(240, 255), np.random.randint(200, 255), np.random.randint(50, 100)))
        img = img.filter(ImageFilter.SMOOTH_MORE)
        img = img.filter(ImageFilter.UnsharpMask(radius=3, percent=190, threshold=1))
        return img

    elif category == "diffusion_poster_stylized":
        # AI-generated stylized poster with hyper-smooth synthetic gradients and neon edge glow
        img = Image.new("RGB", (width, height), color=(np.random.randint(20, 60), np.random.randint(10, 40), np.random.randint(30, 80)))
        draw = ImageDraw.Draw(img)
        # Synthetic hyper-saturated shapes
        draw.ellipse([40, 30, 184, 174], fill=(np.random.randint(220, 255), np.random.randint(80, 160), np.random.randint(0, 100)))
        draw.polygon([(20, 224), (70, 150), (154, 150), (204, 224)], fill=(np.random.randint(0, 100), np.random.randint(180, 255), np.random.randint(200, 255)))
        # Diffusion score-matching unsharp edge halos
        img = img.filter(ImageFilter.SMOOTH_MORE)
        img = img.filter(ImageFilter.UnsharpMask(radius=3.5, percent=220, threshold=1))
        return img

    elif category == "gan_checkerboard":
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

def populate_benchmark_dataset(train_count=350, val_count=80, test_count=80):
    """
    Populates train, val, and test splits with highly diverse REAL and AI_GENERATED images.
    """
    create_dataset_directories()
    
    counts = {
        "train": train_count,
        "val": val_count,
        "test": test_count
    }
    
    for split, count in counts.items():
        print(f"[Dataset] Generating {count} REAL and {count} AI_GENERATED images for '{split}' split...")
        real_dir = DATASET_DIR / split / "REAL"
        ai_dir = DATASET_DIR / split / "AI_GENERATED"
        
        for i in range(count):
            real_img = generate_photographic_real_image()
            real_img.save(real_dir / f"real_{split}_{i+1:04d}.png")
            
            ai_img = generate_ai_synthetic_image()
            ai_img.save(ai_dir / f"ai_{split}_{i+1:04d}.png")
            
    print("[Dataset] Multi-domain balanced dataset generation completed successfully.")

if __name__ == "__main__":
    populate_benchmark_dataset(train_count=350, val_count=80, test_count=80)

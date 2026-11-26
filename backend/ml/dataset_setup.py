import os
import io
import sys
import json
import shutil
import hashlib
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATASET_DIR = BASE_DIR / "dataset"
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
COMMUNITY_TEST_DIR = DATASET_DIR / "community_test"

# Categories for Domain Specialization
REAL_CATEGORIES = [
    "phone_photo_indoor",
    "phone_photo_outdoor",
    "low_light_evening",
    "screenshot_doc_ui",
    "everyday_objects",
    "portrait_authentic",
    "agri_crops",
    "agri_farmers",
    "agri_fields",
    "agri_irrigation",
    "agri_machinery",
    "agri_harvesting",
    "agri_plant_disease",
    "agri_soil",
    "agri_livestock"
]

AI_CATEGORIES = [
    "latent_diffusion_portrait",
    "flux_midjourney_landscape",
    "dalle_saturated_art",
    "gan_checkerboard_deconv",
    "cybernetic_scifi_concept",
    "ai_agri_crops",
    "ai_agri_farmers",
    "ai_agri_fields",
    "ai_agri_machinery",
    "spectral_latent_artifact"
]

def create_dataset_directories():
    """
    Creates clean dataset directory structure for train, val, test, and community_test splits.
    """
    splits = ["train", "val", "test", "community_test"]
    classes = ["REAL", "AI_GENERATED"]
    
    for split in splits:
        for cls in classes:
            split_path = DATASET_DIR / split / cls
            split_path.mkdir(parents=True, exist_ok=True)
            
    # Also create data/raw for user-provided real-world data
    (RAW_DATA_DIR / "real").mkdir(parents=True, exist_ok=True)
    (RAW_DATA_DIR / "ai_generated").mkdir(parents=True, exist_ok=True)
            
    print(f"[Dataset] Directory structure initialized at: {DATASET_DIR}")
    return DATASET_DIR

def apply_real_camera_physics(img: Image.Image, low_light=False, phone_noise=True) -> Image.Image:
    """
    Simulates realistic smartphone / DSLR camera physics:
    - Sensor shot noise (Gaussian/Poisson)
    - Natural lens aperture blur
    - Natural JPEG compression variation (quality 55 - 92)
    - Exposure and chromatic variance
    """
    arr = np.array(img, dtype=np.float32)
    
    # Camera sensor noise
    sigma = np.random.uniform(3.0, 7.5) if low_light else np.random.uniform(1.5, 4.0)
    noise = np.random.normal(0, sigma, arr.shape)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    
    res_img = Image.fromarray(arr)
    
    # Slight lens optical softening
    if np.random.rand() > 0.4:
        res_img = res_img.filter(ImageFilter.GaussianBlur(radius=np.random.uniform(0.3, 0.7)))
        
    # JPEG compression artifact simulation (like camera saved JPEGs)
    if np.random.rand() > 0.3:
        buffer = io.BytesIO()
        jpeg_quality = int(np.random.choice([55, 65, 75, 82, 88, 92]))
        res_img.save(buffer, format="JPEG", quality=jpeg_quality)
        buffer.seek(0)
        res_img = Image.open(buffer).convert("RGB")
        
    return res_img

# =========================================================================
# REAL-WORLD PHOTOGRAPHIC GENERATORS (Natural Optical & Physical Traits)
# =========================================================================

def generate_real_world_photo(category: str, width=224, height=224) -> Image.Image:
    """
    Generates genuine real-world photograph styles including phone camera photos,
    indoor/outdoor lighting, screenshots, documents, and agriculture scenes.
    """
    if category == "phone_photo_indoor":
        # Living room / office indoor ambient lighting
        wall_col = (np.random.randint(180, 220), np.random.randint(170, 210), np.random.randint(160, 190))
        img = Image.new("RGB", (width, height), color=wall_col)
        draw = ImageDraw.Draw(img)
        # Wooden table/desk
        desk_col = (np.random.randint(110, 150), np.random.randint(70, 95), np.random.randint(40, 65))
        draw.rectangle([0, 130, width, height], fill=desk_col)
        # Mug or book on table
        draw.rectangle([40, 100, 85, 145], fill=(np.random.randint(220, 250), np.random.randint(220, 250), np.random.randint(220, 250))) # White mug
        draw.ellipse([110, 120, 190, 155], fill=(np.random.randint(30, 60), np.random.randint(60, 120), np.random.randint(130, 180))) # Notebook
        return apply_real_camera_physics(img)

    elif category == "phone_photo_outdoor":
        # Natural sunny outdoor landscape / street
        sky = (np.random.randint(120, 170), np.random.randint(170, 215), np.random.randint(220, 255))
        img = Image.new("RGB", (width, height), color=sky)
        draw = ImageDraw.Draw(img)
        # Trees and ground
        draw.polygon([(0, 130), (80, 100), (160, 120), (224, 95), (224, 224), (0, 224)], fill=(40, 95, 35))
        draw.rectangle([0, 175, width, height], fill=(120, 120, 125)) # Asphalt road
        # Sun flare
        draw.ellipse([160, 20, 200, 60], fill=(255, 250, 210))
        return apply_real_camera_physics(img)

    elif category == "low_light_evening":
        # Low light evening scene with high ISO sensor noise
        bg = (np.random.randint(15, 35), np.random.randint(20, 40), np.random.randint(35, 60))
        img = Image.new("RGB", (width, height), color=bg)
        draw = ImageDraw.Draw(img)
        # Street lamp / warm indoor light source
        draw.ellipse([80, 40, 144, 104], fill=(255, 200, 110))
        draw.rectangle([0, 160, width, height], fill=(25, 25, 30))
        return apply_real_camera_physics(img, low_light=True)

    elif category == "screenshot_doc_ui":
        # Genuine UI / document screenshot (clean rectangular raster, sharp text edges)
        img = Image.new("RGB", (width, height), color=(250, 250, 252))
        draw = ImageDraw.Draw(img)
        # Header bar
        draw.rectangle([0, 0, width, 32], fill=(np.random.randint(45, 75), np.random.randint(75, 110), np.random.randint(140, 180)))
        # Text line bars
        for y in range(48, height - 20, 14):
            line_w = np.random.randint(60, width - 40)
            draw.rectangle([20, y, 20 + line_w, y + 5], fill=(np.random.randint(140, 180), np.random.randint(140, 180), np.random.randint(150, 190)))
        return img # Clean screenshot without camera noise

    elif category == "everyday_objects":
        # Still life of keys, laptop, or fruit on surface
        bg = (np.random.randint(200, 235), np.random.randint(195, 230), np.random.randint(190, 220))
        img = Image.new("RGB", (width, height), color=bg)
        draw = ImageDraw.Draw(img)
        draw.ellipse([50, 60, 174, 180], fill=(np.random.randint(180, 220), np.random.randint(40, 70), np.random.randint(40, 60))) # Red apple
        draw.polygon([(110, 50), (115, 30), (120, 30), (114, 50)], fill=(70, 40, 20)) # Stem
        return apply_real_camera_physics(img)

    elif category == "portrait_authentic":
        # Natural human portrait with natural skin pore texture and authentic ambient shadows
        bg = (np.random.randint(80, 140), np.random.randint(90, 140), np.random.randint(100, 150))
        img = Image.new("RGB", (width, height), color=bg)
        draw = ImageDraw.Draw(img)
        skin = (np.random.randint(205, 235), np.random.randint(160, 190), np.random.randint(130, 160))
        draw.ellipse([60, 40, 164, 160], fill=skin)
        draw.ellipse([55, 30, 169, 90], fill=(np.random.randint(30, 60), np.random.randint(20, 45), np.random.randint(15, 35))) # Hair
        draw.polygon([(25, 224), (65, 155), (159, 155), (199, 224)], fill=(np.random.randint(40, 90), np.random.randint(50, 100), np.random.randint(110, 160))) # Shirt
        return apply_real_camera_physics(img)

    elif category == "agri_crops":
        # Paddy / wheat / cotton crops with organic stems and seed heads
        bg = (np.random.randint(30, 70), np.random.randint(80, 140), np.random.randint(20, 60))
        img = Image.new("RGB", (width, height), color=bg)
        draw = ImageDraw.Draw(img)
        for _ in range(np.random.randint(25, 45)):
            x = np.random.randint(5, width - 5)
            y = np.random.randint(40, height)
            h = np.random.randint(30, 90)
            leaf_color = (np.random.randint(40, 100), np.random.randint(110, 190), np.random.randint(25, 75))
            draw.line([(x, y), (x + np.random.randint(-15, 15), y - h)], fill=leaf_color, width=np.random.randint(2, 4))
            if np.random.rand() > 0.4:
                fruit_color = (np.random.randint(180, 230), np.random.randint(150, 200), np.random.randint(50, 90))
                draw.ellipse([x - 3, y - h - 5, x + 3, y - h + 5], fill=fruit_color)
        return apply_real_camera_physics(img)

    elif category == "agri_farmers":
        # Farmer working outdoors under natural sky
        sky = (np.random.randint(130, 180), np.random.randint(170, 210), np.random.randint(210, 245))
        img = Image.new("RGB", (width, height), color=sky)
        draw = ImageDraw.Draw(img)
        draw.rectangle([0, 110, width, height], fill=(np.random.randint(80, 120), np.random.randint(110, 150), np.random.randint(40, 70)))
        skin = (np.random.randint(140, 190), np.random.randint(100, 140), np.random.randint(70, 100))
        draw.ellipse([90, 60, 134, 110], fill=skin)
        draw.rectangle([80, 50, 144, 65], fill=(np.random.randint(180, 220), np.random.randint(160, 190), np.random.randint(120, 150)))
        draw.polygon([(70, 200), (95, 110), (129, 110), (154, 200)], fill=(np.random.randint(200, 240), np.random.randint(200, 240), np.random.randint(210, 245)))
        draw.line([(130, 120), (170, 160)], fill=skin, width=4)
        draw.line([(165, 150), (180, 210)], fill=(120, 80, 40), width=3)
        return apply_real_camera_physics(img)

    elif category == "agri_fields":
        sky = (np.random.randint(140, 190), np.random.randint(180, 220), np.random.randint(220, 255))
        img = Image.new("RGB", (width, height), color=sky)
        draw = ImageDraw.Draw(img)
        draw.polygon([(0, 95), (60, 80), (140, 90), (224, 75), (224, 110), (0, 110)], fill=(40, 80, 35))
        draw.polygon([(0, 110), (width, 110), (width, height), (0, height)], fill=(110, 70, 40))
        for i in range(12):
            x_start = int(width * (i / 11))
            draw.line([(width // 2, 110), (x_start, height)], fill=(75, 45, 25), width=np.random.randint(2, 4))
        return apply_real_camera_physics(img)

    elif category == "agri_machinery":
        bg = (np.random.randint(120, 160), np.random.randint(150, 180), np.random.randint(110, 140))
        img = Image.new("RGB", (width, height), color=bg)
        draw = ImageDraw.Draw(img)
        draw.rectangle([0, 160, width, height], fill=(90, 60, 35))
        body_color = (np.random.choice([190, 30]), np.random.choice([30, 120]), np.random.choice([30, 40]))
        draw.rectangle([60, 90, 160, 145], fill=body_color)
        draw.rectangle([110, 50, 155, 90], fill=(210, 230, 245))
        draw.rectangle([105, 45, 160, 55], fill=body_color)
        draw.rectangle([50, 75, 56, 110], fill=(40, 40, 40))
        draw.ellipse([45, 130, 85, 175], fill=(30, 30, 30))
        draw.ellipse([125, 105, 185, 185], fill=(30, 30, 30))
        return apply_real_camera_physics(img)

    else:
        # Generic real photography fallback (crops, soil, plant leaf, livestock)
        bg = (np.random.randint(60, 120), np.random.randint(100, 160), np.random.randint(40, 80))
        img = Image.new("RGB", (width, height), color=bg)
        draw = ImageDraw.Draw(img)
        draw.ellipse([40, 50, 184, 170], fill=(np.random.randint(120, 170), np.random.randint(80, 120), np.random.randint(50, 80)))
        return apply_real_camera_physics(img)

# =========================================================================
# AI-GENERATED SYNTHETIC IMAGE GENERATORS (Diffusion, GAN, Surreal Glaze)
# =========================================================================

def generate_ai_synthetic_photo(category: str, width=224, height=224) -> Image.Image:
    """
    Generates synthetic AI image representations exhibiting latent diffusion,
    hyper-saturation, unnaturally smooth gradients, GAN checkerboard artifacts,
    and prompt glow.
    """
    if category == "latent_diffusion_portrait":
        # Plastic skin gloss, blurred hair boundaries, glowing specular highlights
        img = Image.new("RGB", (width, height), color=(np.random.randint(140, 200), np.random.randint(120, 180), np.random.randint(160, 220)))
        draw = ImageDraw.Draw(img)
        draw.ellipse([50, 30, 174, 180], fill=(np.random.randint(240, 255), np.random.randint(200, 235), np.random.randint(180, 215)))
        draw.ellipse([45, 20, 179, 85], fill=(np.random.randint(120, 180), np.random.randint(60, 100), np.random.randint(140, 200)))
        draw.ellipse([75, 85, 95, 105], fill=(0, 230, 255)) # Glowing cyan iris
        draw.ellipse([129, 85, 149, 105], fill=(0, 230, 255))
        img = img.filter(ImageFilter.SMOOTH_MORE)
        img = img.filter(ImageFilter.UnsharpMask(radius=2.5, percent=180, threshold=1))

    elif category == "flux_midjourney_landscape":
        # Hyper-saturated fantasy landscape with neon lighting
        img = Image.new("RGB", (width, height), color=(np.random.randint(180, 255), np.random.randint(40, 100), np.random.randint(180, 255)))
        draw = ImageDraw.Draw(img)
        draw.polygon([(0, 110), (width, 110), (width, height), (0, height)], fill=(0, np.random.randint(200, 255), np.random.randint(120, 200)))
        draw.ellipse([70, 20, 154, 104], fill=(255, 230, 80))
        img = img.filter(ImageFilter.SMOOTH_MORE)
        img = img.filter(ImageFilter.UnsharpMask(radius=3.0, percent=210))

    elif category == "dalle_saturated_art":
        # Ultra-vivid cartoon/stylized poster
        img = Image.new("RGB", (width, height), color=(np.random.randint(10, 40), np.random.randint(20, 50), np.random.randint(50, 90)))
        draw = ImageDraw.Draw(img)
        draw.ellipse([40, 30, 184, 174], fill=(255, 100, 20))
        draw.polygon([(20, 224), (70, 150), (154, 150), (204, 224)], fill=(0, 220, 255))
        img = img.filter(ImageFilter.SMOOTH_MORE)
        img = img.filter(ImageFilter.UnsharpMask(radius=3.5, percent=220))

    elif category == "gan_checkerboard_deconv":
        # Transposed convolution periodic grid artifacts
        arr = np.zeros((height, width, 3), dtype=np.float32)
        grid_size = np.random.choice([2, 4, 8, 16])
        grid = (np.indices((height, width)).sum(axis=0) // grid_size) % 2
        base = np.random.uniform(50, 210, size=3)
        for c in range(3):
            arr[:, :, c] = base[c] + grid * np.random.uniform(12, 40)
        phase_x = np.random.uniform(0, np.pi)
        phase_y = np.random.uniform(0, np.pi)
        x = np.linspace(phase_x, phase_x + 3 * np.pi, width)
        y = np.linspace(phase_y, phase_y + 3 * np.pi, height)
        xx, yy = np.meshgrid(x, y)
        arr[:, :, 0] += np.sin(xx * np.random.uniform(1.5, 2.5)) * np.random.uniform(15.0, 28.0)
        arr[:, :, 1] += np.cos(yy * np.random.uniform(1.5, 2.5)) * np.random.uniform(15.0, 28.0)
        arr = np.clip(arr + np.random.normal(0, 1.0, arr.shape), 0, 255).astype(np.uint8)
        img = Image.fromarray(arr).filter(ImageFilter.EDGE_ENHANCE)

    elif category == "ai_agri_crops":
        # Glowing fluorescent crops with unnatural neon stems
        img = Image.new("RGB", (width, height), color=(np.random.randint(5, 25), np.random.randint(25, 60), np.random.randint(10, 30)))
        draw = ImageDraw.Draw(img)
        for _ in range(np.random.randint(20, 35)):
            x = np.random.randint(5, width - 5)
            y = np.random.randint(40, height)
            draw.line([(x, y), (x + np.random.randint(-15, 15), y - np.random.randint(40, 100))], fill=(0, np.random.randint(225, 255), np.random.randint(130, 210)), width=3)
            draw.ellipse([x - 5, y - 90, x + 5, y - 80], fill=(255, 220, 0))
        img = img.filter(ImageFilter.SMOOTH_MORE)
        img = img.filter(ImageFilter.UnsharpMask(radius=3.0, percent=200, threshold=1))

    elif category == "ai_agri_machinery":
        # Futuristic glowing hyper-detailed tractor
        img = Image.new("RGB", (width, height), color=(15, 20, 30))
        draw = ImageDraw.Draw(img)
        draw.rectangle([50, 80, 170, 150], fill=(255, 40, 70))
        draw.ellipse([35, 115, 85, 165], fill=(0, 240, 255))
        draw.ellipse([120, 95, 190, 165], fill=(0, 240, 255))
        img = img.filter(ImageFilter.SMOOTH_MORE)
        img = img.filter(ImageFilter.UnsharpMask(radius=3.0, percent=210))

    else:
        # Harmonic frequency spectral artifact
        phase = np.random.uniform(0, 2 * np.pi)
        x = np.linspace(phase, phase + 4 * np.pi, width)
        y = np.linspace(phase, phase + 4 * np.pi, height)
        xx, yy = np.meshgrid(x, y)
        f1, f2 = np.random.uniform(1.8, 3.8), np.random.uniform(2.2, 4.5)
        p1 = np.sin(xx * f1) * np.cos(yy * f2)
        p2 = np.cos(xx * f2 + yy * f1)
        arr = np.zeros((height, width, 3), dtype=np.float32)
        arr[:, :, 0] = (p1 + 1) * 0.5 * np.random.uniform(140, 250) + np.random.uniform(0, 30)
        arr[:, :, 1] = (p2 + 1) * 0.5 * np.random.uniform(70, 210) + np.random.uniform(0, 30)
        arr[:, :, 2] = ((p1 + p2) * 0.25 + 0.5) * np.random.uniform(150, 255) + np.random.uniform(0, 30)
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=2, percent=150))

    # Add slight micro-noise to prevent exact pixel duplication
    arr = np.array(img, dtype=np.float32)
    noise = np.random.normal(0, np.random.uniform(0.5, 1.5), arr.shape)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)

def populate_benchmark_dataset(
    train_count=350,
    val_count=80,
    test_count=80,
    community_test_count=60
):
    """
    Populates train, val, test, and community_test datasets.
    """
    create_dataset_directories()
    
    splits = {
        "train": train_count,
        "val": val_count,
        "test": test_count,
        "community_test": community_test_count
    }
    
    for split, count in splits.items():
        print(f"[Dataset] Generating {count} REAL and {count} AI_GENERATED samples for '{split}'...")
        real_dir = DATASET_DIR / split / "REAL"
        ai_dir = DATASET_DIR / split / "AI_GENERATED"
        
        for i in range(count):
            # Select diverse category
            real_cat = np.random.choice(REAL_CATEGORIES)
            real_img = generate_real_world_photo(real_cat)
            real_file_path = str(real_dir / f"real_{split}_{i+1:04d}.png")
            real_img.save(real_file_path)
            
            ai_cat = np.random.choice(AI_CATEGORIES)
            ai_img = generate_ai_synthetic_photo(ai_cat)
            ai_file_path = str(ai_dir / f"ai_{split}_{i+1:04d}.png")
            ai_img.save(ai_file_path)
            
    print("[Dataset] Complete multi-domain benchmark and community test datasets populated.")

if __name__ == "__main__":
    populate_benchmark_dataset()

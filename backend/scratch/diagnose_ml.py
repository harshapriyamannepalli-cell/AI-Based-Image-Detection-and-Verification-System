import os
import sys
from pathlib import Path

# Add backend directory to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
import tensorflow as tf
from PIL import Image
from ml.data_loader import load_datasets
from ml.predictor import ImagePredictor, predict_single_image
from ml.model_loader import ModelLoader

def run_ml_diagnosis():
    print("=" * 70)
    print("  DEEP LEARNING PIPELINE DIAGNOSTIC REPORT")
    print("=" * 70)

    # 1. Dataset Directory and Class Label Mapping Check
    dataset_dir = BASE_DIR.parent / "dataset"
    print(f"\n[1] DATASET DIRECTORY CHECK: {dataset_dir}")
    for split in ["train", "val", "test"]:
        for cls in ["REAL", "AI_GENERATED"]:
            p = dataset_dir / split / cls
            count = len(list(p.glob("*.*"))) if p.exists() else 0
            print(f"  - {split}/{cls}: {count} files")

    # 2. Check TensorFlow dataset inferred class names
    print("\n[2] CHECKING CLASS NAMES AND INDICES IN DATA_LOADER")
    train_ds, val_ds, test_ds, class_names = load_datasets()
    print(f"  - Explicit class_names passed: {class_names}")

    # Inspect natural alphabetical directory sorting
    train_dir = dataset_dir / "train"
    subdirs = sorted([d.name for d in train_dir.iterdir() if d.is_dir()])
    print(f"  - Filesystem natural alphabetical subdirectories: {subdirs}")
    print(f"    Notice: In default alphabetical order: 0 = '{subdirs[0]}', 1 = '{subdirs[1]}'")
    print(f"    In data_loader with explicit class_names: 0 = '{class_names[0]}', 1 = '{class_names[1]}'")

    # 3. Model Architecture & Preprocessing Check
    print("\n[3] CHECKING MODEL & PREPROCESSING PIPELINE")
    model_path = BASE_DIR / "model" / "ai_detector_cnn.keras"
    print(f"  - Model path: {model_path} (Exists: {model_path.exists()})")
    
    loader = ModelLoader()
    model = loader.load_model()
    if model:
        print(f"  - Model inputs: {model.input_shape}")
        print(f"  - Model outputs: {model.output_shape}")
        print(f"  - Final layer: {model.layers[-1].name} ({model.layers[-1].activation.__name__})")
        print(f"  - Preprocessing layer in model: {[l.name for l in model.layers if 'preprocess_input' in l.name]}")

    # 4. Direct Standalone Prediction on Test Set Samples
    print("\n[4] DIRECT PREDICTION ON ALL TEST SAMPLES")
    predictor = ImagePredictor()
    
    test_real_dir = dataset_dir / "test" / "REAL"
    test_ai_dir = dataset_dir / "test" / "AI_GENERATED"

    real_files = list(test_real_dir.glob("*.png"))[:10]
    ai_files = list(test_ai_dir.glob("*.png"))[:10]

    print("\n--- Testing 10 REAL Samples ---")
    real_errors = 0
    for f in real_files:
        res = predictor.predict(str(f))
        print(f"  File: {f.name} | True: REAL | Pred: {res['prediction']:<12} | Raw prob: {res['raw_probability']:.6f} | Conf: {res['confidence_score']}%")
        if res['prediction'] != 'REAL':
            real_errors += 1

    print("\n--- Testing 10 AI_GENERATED Samples ---")
    ai_errors = 0
    for f in ai_files:
        res = predictor.predict(str(f))
        print(f"  File: {f.name} | True: AI_GEN | Pred: {res['prediction']:<12} | Raw prob: {res['raw_probability']:.6f} | Conf: {res['confidence_score']}%")
        if res['prediction'] != 'AI_GENERATED':
            ai_errors += 1

    print(f"\nSummary: Real Errors = {real_errors}/10, AI Errors = {ai_errors}/10")

if __name__ == "__main__":
    run_ml_diagnosis()

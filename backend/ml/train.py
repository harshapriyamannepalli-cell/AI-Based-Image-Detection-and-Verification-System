import json
import os
import sys
import time
from pathlib import Path

# Add backend directory to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tensorflow as tf

from ml.data_loader import load_datasets
from ml.model_builder import (
    build_efficientnetv2_model,
    build_mobilenetv2_model,
    unfreeze_for_finetuning
)

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "model"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

EFFICIENTNET_PATH = MODEL_DIR / "efficientnetv2_detector.keras"
MOBILENET_PATH = MODEL_DIR / "mobilenetv2_detector.keras"
LEGACY_PATH = MODEL_DIR / "ai_detector_cnn.keras"

def plot_training_curves(history_stage1, history_stage2, model_name: str, save_path: Path):
    """
    Plots and saves training/validation accuracy and loss curves across both training stages.
    """
    acc = history_stage1.history.get("accuracy", []) + history_stage2.history.get("accuracy", [])
    val_acc = history_stage1.history.get("val_accuracy", []) + history_stage2.history.get("val_accuracy", [])
    loss = history_stage1.history.get("loss", []) + history_stage2.history.get("loss", [])
    val_loss = history_stage1.history.get("val_loss", []) + history_stage2.history.get("val_loss", [])
    epochs_range = range(1, len(acc) + 1)
    split_epoch = len(history_stage1.history.get("accuracy", []))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

    # Accuracy Plot
    ax1.plot(epochs_range, [v * 100 for v in acc], label="Training Accuracy", color="#2563eb", linewidth=2.5)
    ax1.plot(epochs_range, [v * 100 for v in val_acc], label="Validation Accuracy", color="#7c3aed", linewidth=2.5, linestyle="--")
    if split_epoch > 0:
        ax1.axvline(x=split_epoch, color="#10b981", linestyle=":", label="Fine-Tuning Start (Unfrozen Base)")
    ax1.set_title(f"{model_name} - Accuracy Curves", fontsize=12, fontweight="bold")
    ax1.set_xlabel("Epochs")
    ax1.set_ylabel("Accuracy (%)")
    ax1.legend(loc="lower right")
    ax1.grid(True, linestyle=":", alpha=0.6)

    # Loss Plot
    ax2.plot(epochs_range, loss, label="Training Loss", color="#dc2626", linewidth=2.5)
    ax2.plot(epochs_range, val_loss, label="Validation Loss", color="#d97706", linewidth=2.5, linestyle="--")
    if split_epoch > 0:
        ax2.axvline(x=split_epoch, color="#10b981", linestyle=":", label="Fine-Tuning Start")
    ax2.set_title(f"{model_name} - Binary Cross-Entropy Loss", fontsize=12, fontweight="bold")
    ax2.set_xlabel("Epochs")
    ax2.set_ylabel("Loss")
    ax2.legend(loc="upper right")
    ax2.grid(True, linestyle=":", alpha=0.6)

    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    plt.close()
    print(f"[Training] Saved training curves for {model_name} to: {save_path}")

def train_single_architecture(
    model_type: str = "efficientnetv2",
    stage1_epochs: int = 5,
    stage2_epochs: int = 5,
    batch_size: int = 16
):
    """
    Executes two-stage transfer learning training for a specific architecture.
    """
    is_efficientnet = "efficientnet" in model_type.lower()
    model_display_name = "EfficientNetV2B0 (Advanced CNN)" if is_efficientnet else "MobileNetV2 (Baseline CNN)"
    save_path = EFFICIENTNET_PATH if is_efficientnet else MOBILENET_PATH

    print("=" * 70)
    print(f"  TRAINING DEEP LEARNING MODEL: {model_display_name.upper()}")
    print("=" * 70)

    # 1. Load Datasets
    train_ds, val_ds, test_ds, class_names = load_datasets(batch_size=batch_size)

    # 2. Stage 1: Build model with frozen base
    print(f"\n[Stage 1/2] Feature Extraction (Frozen Base) - {model_display_name}...")
    if is_efficientnet:
        model, base_model = build_efficientnetv2_model(learning_rate=1e-4, use_augmentation=True)
    else:
        model, base_model = build_mobilenetv2_model(learning_rate=1e-4, use_augmentation=True)

    callbacks_stage1 = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=3,
            restore_best_weights=True,
            verbose=1
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=2,
            min_lr=1e-6,
            verbose=1
        ),
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(save_path),
            monitor="val_accuracy",
            save_best_only=True,
            verbose=1
        )
    ]

    history1 = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=stage1_epochs,
        callbacks=callbacks_stage1
    )

    # 3. Stage 2: Fine-Tuning with top layers unfrozen
    print(f"\n[Stage 2/2] Fine-Tuning Top Convolutional Blocks (Unfrozen Base)...")
    unfreeze_layers = 35 if is_efficientnet else 30
    model = unfreeze_for_finetuning(
        model,
        base_model,
        num_layers_to_unfreeze=unfreeze_layers,
        fine_tune_lr=1e-5
    )

    callbacks_stage2 = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=3,
            restore_best_weights=True,
            verbose=1
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=2,
            min_lr=1e-7,
            verbose=1
        ),
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(save_path),
            monitor="val_accuracy",
            save_best_only=True,
            verbose=1
        )
    ]

    history2 = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=stage2_epochs,
        callbacks=callbacks_stage2
    )

    # Save final model weights
    model.save(str(save_path))
    print(f"\n[Model] Successfully trained and saved {model_display_name} to {save_path}")

    # Also update legacy path for fallback
    model.save(str(LEGACY_PATH))

    # Save training curves plot
    prefix = "efficientnetv2" if is_efficientnet else "mobilenetv2"
    curve_img_path = MODEL_DIR / f"{prefix}_training_history.png"
    plot_training_curves(history1, history2, model_display_name, curve_img_path)

    combined_history = {
        "model_name": model_display_name,
        "architecture": prefix,
        "accuracy": [float(v) for v in history1.history.get("accuracy", []) + history2.history.get("accuracy", [])],
        "val_accuracy": [float(v) for v in history1.history.get("val_accuracy", []) + history2.history.get("val_accuracy", [])],
        "loss": [float(v) for v in history1.history.get("loss", []) + history2.history.get("loss", [])],
        "val_loss": [float(v) for v in history1.history.get("val_loss", []) + history2.history.get("val_loss", [])],
    }

    history_json_path = MODEL_DIR / f"{prefix}_training_history.json"
    with open(history_json_path, "w") as f:
        json.dump(combined_history, f, indent=2)

    return model, combined_history

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Train AI Detector Models")
    parser.add_argument("--model", type=str, default="efficientnetv2", choices=["efficientnetv2", "mobilenetv2", "all"])
    parser.add_argument("--stage1_epochs", type=int, default=5)
    parser.add_argument("--stage2_epochs", type=int, default=5)
    parser.add_argument("--batch_size", type=int, default=16)
    args = parser.parse_args()

    start_total = time.time()
    if args.model == "all":
        train_single_architecture("mobilenetv2", args.stage1_epochs, args.stage2_epochs, args.batch_size)
        train_single_architecture("efficientnetv2", args.stage1_epochs, args.stage2_epochs, args.batch_size)
    else:
        train_single_architecture(args.model, args.stage1_epochs, args.stage2_epochs, args.batch_size)
        
    print(f"\nTraining pipeline completed in {round(time.time() - start_total, 2)}s.")

if __name__ == "__main__":
    main()

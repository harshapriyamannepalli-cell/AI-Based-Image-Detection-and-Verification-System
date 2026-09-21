import json
import os
import sys
from pathlib import Path

# Add backend directory to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tensorflow as tf

from ml.data_loader import load_datasets
from ml.model_builder import build_transfer_learning_model, unfreeze_for_finetuning

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "model"
MODEL_DIR.mkdir(parents=True, exist_ok=True)
MODEL_SAVE_PATH = MODEL_DIR / "ai_detector_cnn.keras"

def plot_training_history(history_stage1, history_stage2, save_path):
    """
    Plots and saves training/validation accuracy and loss curves across both training stages.
    """
    acc = history_stage1.history.get("accuracy", []) + history_stage2.history.get("accuracy", [])
    val_acc = history_stage1.history.get("val_accuracy", []) + history_stage2.history.get("val_accuracy", [])
    loss = history_stage1.history.get("loss", []) + history_stage2.history.get("loss", [])
    val_loss = history_stage1.history.get("val_loss", []) + history_stage2.history.get("val_loss", [])
    epochs_range = range(1, len(acc) + 1)
    split_epoch = len(history_stage1.history.get("accuracy", []))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    # Accuracy Plot
    ax1.plot(epochs_range, acc, label="Training Accuracy", color="#2563eb", linewidth=2)
    ax1.plot(epochs_range, val_acc, label="Validation Accuracy", color="#7c3aed", linewidth=2, linestyle="--")
    if split_epoch > 0:
        ax1.axvline(x=split_epoch, color="#10b981", linestyle=":", label="Fine-Tuning Start")
    ax1.set_title("Training and Validation Accuracy", fontsize=12, fontweight="bold")
    ax1.set_xlabel("Epochs")
    ax1.set_ylabel("Accuracy")
    ax1.legend(loc="lower right")
    ax1.grid(True, linestyle=":", alpha=0.6)

    # Loss Plot
    ax2.plot(epochs_range, loss, label="Training Loss", color="#dc2626", linewidth=2)
    ax2.plot(epochs_range, val_loss, label="Validation Loss", color="#d97706", linewidth=2, linestyle="--")
    if split_epoch > 0:
        ax2.axvline(x=split_epoch, color="#10b981", linestyle=":", label="Fine-Tuning Start")
    ax2.set_title("Training and Validation Loss", fontsize=12, fontweight="bold")
    ax2.set_xlabel("Epochs")
    ax2.set_ylabel("Binary Cross-Entropy Loss")
    ax2.legend(loc="upper right")
    ax2.grid(True, linestyle=":", alpha=0.6)

    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    plt.close()
    print(f"[Training] Training curves saved to {save_path}")

def train_model(stage1_epochs=6, stage2_epochs=6, batch_size=16):
    """
    Trains the CNN Transfer Learning classifier on the dataset using a 2-stage strategy:
    1. Feature Extraction (Base Frozen)
    2. Fine-Tuning (Top Conv Blocks Unfrozen)
    """
    print("=" * 65)
    print("  AI IMAGE DETECTOR - TWO-STAGE TRANSFER LEARNING TRAINING")
    print("=" * 65)

    # 1. Load Data
    train_ds, val_ds, test_ds, class_names = load_datasets(batch_size=batch_size)
    print(f"[DataLoader] Classes: {class_names} (0 = REAL, 1 = AI_GENERATED)")

    # 2. Stage 1: Build Model with Frozen Base
    print("\n--- STAGE 1: Feature Extraction (Frozen Base) ---")
    model, base_model = build_transfer_learning_model(
        input_shape=(224, 224, 3),
        learning_rate=1e-4,
        use_augmentation=True
    )

    callbacks_stage1 = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=4,
            restore_best_weights=True,
            verbose=1
        ),
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(MODEL_SAVE_PATH),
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

    # 3. Stage 2: Unfreeze top layers for fine-tuning
    print("\n--- STAGE 2: Convolutional Fine-Tuning ---")
    model = unfreeze_for_finetuning(
        model,
        base_model,
        num_layers_to_unfreeze=30,
        fine_tune_lr=1e-5
    )

    callbacks_stage2 = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=4,
            restore_best_weights=True,
            verbose=1
        ),
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(MODEL_SAVE_PATH),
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

    # Save final model
    model.save(str(MODEL_SAVE_PATH))
    print(f"\n[Model] Final trained model saved successfully at: {MODEL_SAVE_PATH}")

    # 4. Save history plots & JSON
    history_img_path = MODEL_DIR / "training_history.png"
    plot_training_history(history1, history2, history_img_path)

    combined_history = {
        "accuracy": [float(v) for v in history1.history.get("accuracy", []) + history2.history.get("accuracy", [])],
        "val_accuracy": [float(v) for v in history1.history.get("val_accuracy", []) + history2.history.get("val_accuracy", [])],
        "loss": [float(v) for v in history1.history.get("loss", []) + history2.history.get("loss", [])],
        "val_loss": [float(v) for v in history1.history.get("val_loss", []) + history2.history.get("val_loss", [])],
    }

    history_json_path = MODEL_DIR / "training_history.json"
    with open(history_json_path, "w") as f:
        json.dump(combined_history, f, indent=2)

    return model, combined_history

if __name__ == "__main__":
    train_model(stage1_epochs=6, stage2_epochs=6, batch_size=16)

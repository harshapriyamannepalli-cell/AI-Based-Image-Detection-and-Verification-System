import os
from pathlib import Path
import tensorflow as tf

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATASET_DIR = BASE_DIR / "dataset"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 16

def get_data_augmentation_layers():
    """
    Realistic training-only data augmentation pipeline.
    Applies subtle geometric, lighting, and sensor transformations:
    - Horizontal flipping
    - Slight rotation (+/- 8%)
    - Slight zoom / crop (+/- 8%)
    - Contrast and brightness variance (+/- 12%)
    - Micro-Gaussian sensor noise (simulating camera ISO variance)
    
    Prevents overfitting while preserving essential optical frequency traits.
    """
    return tf.keras.Sequential([
        tf.keras.layers.RandomFlip("horizontal"),
        tf.keras.layers.RandomRotation(0.08),
        tf.keras.layers.RandomZoom(0.08),
        tf.keras.layers.RandomContrast(0.12),
        tf.keras.layers.RandomBrightness(0.12),
        tf.keras.layers.GaussianNoise(0.02)
    ], name="training_data_augmentation")

def load_datasets(image_size=IMAGE_SIZE, batch_size=BATCH_SIZE):
    """
    Loads train, validation, and test datasets from directory structure.
    Class 0: REAL
    Class 1: AI_GENERATED
    """
    train_dir = DATASET_DIR / "train"
    val_dir = DATASET_DIR / "val"
    test_dir = DATASET_DIR / "test"

    print(f"[DataLoader] Loading standard datasets from {DATASET_DIR}...")

    # Class names mapping: REAL -> 0, AI_GENERATED -> 1
    class_names = ["REAL", "AI_GENERATED"]

    train_ds = tf.keras.utils.image_dataset_from_directory(
        train_dir,
        labels="inferred",
        label_mode="binary",
        class_names=class_names,
        color_mode="rgb",
        batch_size=batch_size,
        image_size=image_size,
        shuffle=True,
        seed=42
    )

    val_ds = tf.keras.utils.image_dataset_from_directory(
        val_dir,
        labels="inferred",
        label_mode="binary",
        class_names=class_names,
        color_mode="rgb",
        batch_size=batch_size,
        image_size=image_size,
        shuffle=False
    )

    test_ds = tf.keras.utils.image_dataset_from_directory(
        test_dir,
        labels="inferred",
        label_mode="binary",
        class_names=class_names,
        color_mode="rgb",
        batch_size=batch_size,
        image_size=image_size,
        shuffle=False
    )

    # Performance optimization: caching and prefetching
    AUTOTUNE = tf.data.AUTOTUNE
    train_ds = train_ds.cache().prefetch(buffer_size=AUTOTUNE)
    val_ds = val_ds.cache().prefetch(buffer_size=AUTOTUNE)
    test_ds = test_ds.cache().prefetch(buffer_size=AUTOTUNE)

    return train_ds, val_ds, test_ds, class_names

def load_community_test_dataset(image_size=IMAGE_SIZE, batch_size=BATCH_SIZE):
    """
    Loads dedicated real-world community holdout test dataset.
    """
    comm_test_dir = DATASET_DIR / "community_test"
    class_names = ["REAL", "AI_GENERATED"]
    
    if not comm_test_dir.exists():
        raise FileNotFoundError(f"Community test dataset directory not found at {comm_test_dir}")

    comm_ds = tf.keras.utils.image_dataset_from_directory(
        comm_test_dir,
        labels="inferred",
        label_mode="binary",
        class_names=class_names,
        color_mode="rgb",
        batch_size=batch_size,
        image_size=image_size,
        shuffle=False
    )

    AUTOTUNE = tf.data.AUTOTUNE
    comm_ds = comm_ds.cache().prefetch(buffer_size=AUTOTUNE)
    return comm_ds, class_names

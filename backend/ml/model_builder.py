import tensorflow as tf
from typing import Tuple, Optional
from .data_loader import get_data_augmentation_layers

def build_mobilenetv2_model(
    input_shape: Tuple[int, int, int] = (224, 224, 3),
    learning_rate: float = 1e-4,
    use_augmentation: bool = True
) -> Tuple[tf.keras.Model, tf.keras.Model]:
    """
    Constructs the Baseline MobileNetV2 Deep Learning Binary Classifier.
    
    Architecture:
    1. Input Layer (224, 224, 3)
    2. Data Augmentation Pipeline (RandomFlip, RandomRotation, RandomZoom, RandomContrast)
    3. MobileNetV2 Preprocessing Layer [-1.0, 1.0]
    4. MobileNetV2 Pretrained Convolutional Base (Frozen ImageNet weights initially)
    5. Global Average Pooling 2D
    6. Batch Normalization
    7. Dense Layer (128 units, ReLU) + Dropout (0.3)
    8. Dense Layer (64 units, ReLU) + Dropout (0.2)
    9. Output Dense Layer (1 unit, Sigmoid activation) -> AI_GENERATED Probability
    """
    inputs = tf.keras.Input(shape=input_shape, name="input_image")
    
    # 1. Augmentation during training
    x = inputs
    if use_augmentation:
        augmentation = get_data_augmentation_layers()
        x = augmentation(x)

    # 2. Rescale pixel values for MobileNetV2 to [-1, 1]
    x = tf.keras.applications.mobilenet_v2.preprocess_input(x)

    # 3. Pretrained CNN Base
    base_model = tf.keras.applications.MobileNetV2(
        input_shape=input_shape,
        include_top=False,
        weights="imagenet"
    )
    base_model.trainable = False  # Initial feature extraction phase

    x = base_model(x, training=False)

    # 4. Custom Classification Head
    x = tf.keras.layers.GlobalAveragePooling2D(name="global_avg_pool")(x)
    x = tf.keras.layers.BatchNormalization(name="batch_norm")(x)
    
    x = tf.keras.layers.Dense(128, activation="relu", name="dense_128")(x)
    x = tf.keras.layers.Dropout(0.3, name="dropout_1")(x)
    
    x = tf.keras.layers.Dense(64, activation="relu", name="dense_64")(x)
    x = tf.keras.layers.Dropout(0.2, name="dropout_2")(x)
    
    outputs = tf.keras.layers.Dense(1, activation="sigmoid", name="classification_output")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="MobileNetV2_Baseline_Detector")

    optimizer = tf.keras.optimizers.Adam(learning_rate=learning_rate)
    model.compile(
        optimizer=optimizer,
        loss=tf.keras.losses.BinaryCrossentropy(),
        metrics=[
            "accuracy",
            tf.keras.metrics.Precision(name="precision"),
            tf.keras.metrics.Recall(name="recall")
        ]
    )

    return model, base_model

def build_efficientnetv2_model(
    input_shape: Tuple[int, int, int] = (224, 224, 3),
    learning_rate: float = 1e-4,
    use_augmentation: bool = True
) -> Tuple[tf.keras.Model, tf.keras.Model]:
    """
    Constructs the Advanced EfficientNetV2B0 Deep Learning Binary Classifier.
    
    Architecture:
    1. Input Layer (224, 224, 3)
    2. Data Augmentation Pipeline (RandomFlip, RandomRotation, RandomZoom, RandomContrast)
    3. EfficientNetV2 Preprocessing Layer [0, 255] -> normalized
    4. EfficientNetV2B0 Pretrained Fused-MBConv Base (Frozen ImageNet weights initially)
    5. Global Average Pooling 2D
    6. Batch Normalization
    7. Dense Layer (128 units, ReLU) + Dropout (0.3)
    8. Dense Layer (64 units, ReLU) + Dropout (0.2)
    9. Output Dense Layer (1 unit, Sigmoid activation) -> AI_GENERATED Probability
    """
    inputs = tf.keras.Input(shape=input_shape, name="input_image")
    
    # 1. Augmentation during training
    x = inputs
    if use_augmentation:
        augmentation = get_data_augmentation_layers()
        x = augmentation(x)

    # 2. Rescale pixel values for EfficientNetV2
    x = tf.keras.applications.efficientnet_v2.preprocess_input(x)

    # 3. Pretrained EfficientNetV2B0 Base
    base_model = tf.keras.applications.EfficientNetV2B0(
        input_shape=input_shape,
        include_top=False,
        weights="imagenet"
    )
    base_model.trainable = False  # Initial feature extraction phase

    x = base_model(x, training=False)

    # 4. Custom Classification Head
    x = tf.keras.layers.GlobalAveragePooling2D(name="global_avg_pool")(x)
    x = tf.keras.layers.BatchNormalization(name="batch_norm")(x)
    
    x = tf.keras.layers.Dense(128, activation="relu", name="dense_128")(x)
    x = tf.keras.layers.Dropout(0.3, name="dropout_1")(x)
    
    x = tf.keras.layers.Dense(64, activation="relu", name="dense_64")(x)
    x = tf.keras.layers.Dropout(0.2, name="dropout_2")(x)
    
    outputs = tf.keras.layers.Dense(1, activation="sigmoid", name="classification_output")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="EfficientNetV2B0_Advanced_Detector")

    optimizer = tf.keras.optimizers.Adam(learning_rate=learning_rate)
    model.compile(
        optimizer=optimizer,
        loss=tf.keras.losses.BinaryCrossentropy(),
        metrics=[
            "accuracy",
            tf.keras.metrics.Precision(name="precision"),
            tf.keras.metrics.Recall(name="recall")
        ]
    )

    return model, base_model

def build_transfer_learning_model(
    architecture: str = "efficientnetv2",
    input_shape: Tuple[int, int, int] = (224, 224, 3),
    learning_rate: float = 1e-4,
    use_augmentation: bool = True
) -> Tuple[tf.keras.Model, tf.keras.Model]:
    """
    Factory function for building either MobileNetV2 (Baseline) or EfficientNetV2B0 (Advanced).
    """
    arch = architecture.lower().strip()
    if "mobilenet" in arch:
        return build_mobilenetv2_model(input_shape, learning_rate, use_augmentation)
    elif "efficientnet" in arch:
        return build_efficientnetv2_model(input_shape, learning_rate, use_augmentation)
    else:
        # Default to EfficientNetV2B0
        return build_efficientnetv2_model(input_shape, learning_rate, use_augmentation)

def unfreeze_for_finetuning(model: tf.keras.Model, base_model: tf.keras.Model, num_layers_to_unfreeze: int = 30, fine_tune_lr: float = 1e-5) -> tf.keras.Model:
    """
    Unfreezes the top N convolutional layers of the base model for fine-tuning.
    Allows deeper convolutional filters to adapt to fine generative artifacts.
    """
    base_model.trainable = True

    # Freeze all layers before the top N layers
    for layer in base_model.layers[:-num_layers_to_unfreeze]:
        layer.trainable = False

    for layer in base_model.layers[-num_layers_to_unfreeze:]:
        # Keep BatchNormalization layers in inference mode for training stability
        if isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = False
        else:
            layer.trainable = True

    # Recompile with lower learning rate for stable fine-tuning
    optimizer = tf.keras.optimizers.Adam(learning_rate=fine_tune_lr)
    model.compile(
        optimizer=optimizer,
        loss=tf.keras.losses.BinaryCrossentropy(),
        metrics=[
            "accuracy",
            tf.keras.metrics.Precision(name="precision"),
            tf.keras.metrics.Recall(name="recall")
        ]
    )

    print(f"[ModelBuilder] Unfroze top {num_layers_to_unfreeze} layers for fine-tuning (lr={fine_tune_lr}).")
    return model

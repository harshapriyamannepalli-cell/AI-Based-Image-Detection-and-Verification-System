import tensorflow as tf
from .data_loader import get_data_augmentation_layers

def build_transfer_learning_model(
    input_shape=(224, 224, 3),
    learning_rate=1e-4,
    use_augmentation=True
):
    """
    Constructs a Deep Learning Binary Classifier using Transfer Learning.
    
    Architecture:
    1. Input Layer (224, 224, 3)
    2. Data Augmentation Pipeline (RandomFlip, RandomRotation, RandomZoom, RandomContrast)
    3. MobileNetV2 Pretrained Convolutional Base (Frozen ImageNet weights initially)
    4. Global Average Pooling 2D
    5. Batch Normalization
    6. Dense Fully Connected Layer (128 units, ReLU)
    7. Dropout Regularization (0.3)
    8. Dense Fully Connected Layer (64 units, ReLU)
    9. Dropout Regularization (0.2)
    10. Output Dense Layer (1 unit, Sigmoid activation)
    """
    inputs = tf.keras.Input(shape=input_shape, name="input_image")
    
    # 1. Data augmentation during training
    x = inputs
    if use_augmentation:
        augmentation = get_data_augmentation_layers()
        x = augmentation(x)

    # 2. Rescale pixel values for MobileNetV2 [-1, 1]
    x = tf.keras.applications.mobilenet_v2.preprocess_input(x)

    # 3. Pretrained CNN Base (MobileNetV2 feature extractor)
    base_model = tf.keras.applications.MobileNetV2(
        input_shape=input_shape,
        include_top=False,
        weights="imagenet"
    )
    base_model.trainable = False  # Initial transfer learning phase

    x = base_model(x, training=False)

    # 4. Custom Classification Head
    x = tf.keras.layers.GlobalAveragePooling2D(name="global_avg_pool")(x)
    x = tf.keras.layers.BatchNormalization(name="batch_norm")(x)
    
    x = tf.keras.layers.Dense(128, activation="relu", name="dense_128")(x)
    x = tf.keras.layers.Dropout(0.3, name="dropout_1")(x)
    
    x = tf.keras.layers.Dense(64, activation="relu", name="dense_64")(x)
    x = tf.keras.layers.Dropout(0.2, name="dropout_2")(x)
    
    # Sigmoid activation outputs probability of class 1 (AI_GENERATED)
    outputs = tf.keras.layers.Dense(1, activation="sigmoid", name="classification_output")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="AI_Generated_Image_Detector_CNN")

    # Compile model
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

def unfreeze_for_finetuning(model, base_model, num_layers_to_unfreeze=30, fine_tune_lr=1e-5):
    """
    Unfreezes the top N convolutional layers of the base model for fine-tuning.
    Allows convolutional feature filters to specialize in subtle generative AI artifacts.
    """
    base_model.trainable = True

    # Freeze all layers before the top N layers
    for layer in base_model.layers[:-num_layers_to_unfreeze]:
        layer.trainable = False

    for layer in base_model.layers[-num_layers_to_unfreeze:]:
        # Keep BatchNormalization in inference mode for stability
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

import base64
import io
import cv2
import numpy as np
import tensorflow as tf
from PIL import Image
from typing import Optional, Tuple

class GradCAMGenerator:
    """
    Grad-CAM (Gradient-Weighted Class Activation Mapping) Visualizer:
    Calculates exact gradients of the classification output with respect to the
    last convolutional feature map of the backbone base model (MobileNetV2 / EfficientNetV2).
    """

    @classmethod
    def find_conv_and_head(cls, model: tf.keras.Model):
        """
        Locates the nested base CNN model, last convolutional layer,
        and constructs decoupled feature and classification pipelines.
        """
        base_model = None
        base_layer_idx = -1

        for idx, layer in enumerate(model.layers):
            if isinstance(layer, tf.keras.Model) or hasattr(layer, "layers"):
                base_model = layer
                base_layer_idx = idx
                break

        if base_model is None:
            return None, None, None

        # Locate last Conv2D in base model
        last_conv_layer = None
        for layer in reversed(base_model.layers):
            if isinstance(layer, (tf.keras.layers.Conv2D, tf.keras.layers.DepthwiseConv2D)):
                last_conv_layer = layer
                break

        if last_conv_layer is None:
            return None, None, None

        # Build feature extractor for base model
        feature_extractor = tf.keras.Model(
            inputs=base_model.inputs,
            outputs=last_conv_layer.output,
            name="gradcam_feature_extractor"
        )

        # Build head model for subsequent layers
        head_layers = model.layers[base_layer_idx + 1:]
        
        return feature_extractor, head_layers, last_conv_layer

    @classmethod
    def generate_heatmap(
        cls,
        model: tf.keras.Model,
        img_array: np.ndarray,
        pred_index: Optional[int] = None
    ) -> np.ndarray:
        """
        Computes Grad-CAM 2D heatmap [224, 224] for an input image batch [1, 224, 224, 3].
        """
        try:
            # Model specific preprocessing if needed
            preprocessed_input = img_array
            # Check if model has a preprocessing layer at index 1 or 2
            for layer in model.layers[:3]:
                if "preprocess" in layer.name.lower() or "rescaling" in layer.name.lower():
                    try:
                        preprocessed_input = layer(preprocessed_input)
                    except Exception:
                        pass

            feature_extractor, head_layers, _ = cls.find_conv_and_head(model)
            if feature_extractor is None or not head_layers:
                # Frequency gradient fallback
                return cls._compute_saliency_fallback(img_array)

            with tf.GradientTape() as tape:
                # 1. Forward pass through feature extractor
                conv_outputs = feature_extractor(preprocessed_input)
                tape.watch(conv_outputs)

                # 2. Forward pass through remaining classification head
                x = conv_outputs
                for layer in head_layers:
                    x = layer(x)
                predictions = x

                if pred_index is None:
                    loss = predictions[:, 0]
                else:
                    loss = predictions[:, pred_index]

            # 3. Gradients of predicted class w.r.t. conv outputs
            grads = tape.gradient(loss, conv_outputs)
            if grads is None:
                return cls._compute_saliency_fallback(img_array)

            # 4. Global average pooling of gradients
            pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))

            # 5. Weighted combination of activation channels
            conv_outputs = conv_outputs[0]
            heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
            heatmap = tf.squeeze(heatmap)

            # 6. Apply ReLU and normalize between 0 and 1
            heatmap = tf.maximum(heatmap, 0.0)
            max_val = tf.math.reduce_max(heatmap)
            if max_val > 0:
                heatmap = heatmap / max_val
            return heatmap.numpy()

        except Exception as e:
            print(f"[GradCAM] Grad-CAM computation note: {e}, using frequency saliency.")
            return cls._compute_saliency_fallback(img_array)

    @staticmethod
    def _compute_saliency_fallback(img_array: np.ndarray) -> np.ndarray:
        """High-pass gradient saliency fallback."""
        img_slice = img_array[0]
        gray = np.mean(img_slice, axis=-1).astype(np.float32)
        gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
        mag = cv2.magnitude(gx, gy)
        mag = cv2.GaussianBlur(mag, (15, 15), 0)
        max_m = np.max(mag)
        return (mag / max_m) if max_m > 0 else np.ones((224, 224), dtype=np.float32) * 0.5

    @classmethod
    def create_gradcam_overlay(
        cls,
        image_path: str,
        model: tf.keras.Model,
        img_batch: np.ndarray,
        alpha: float = 0.45
    ) -> Tuple[str, str]:
        """
        Overlays the computed Grad-CAM heatmap on the original image.
        Returns:
            - base64 data URL of the overlay image
            - base64 data URL of the standalone heatmap
        """
        # 1. Compute raw heatmap [H, W] in [0.0, 1.0]
        heatmap = cls.generate_heatmap(model, img_batch)

        # 2. Resize heatmap to match original image dimensions
        orig_img = cv2.imread(image_path)
        if orig_img is None:
            with Image.open(image_path) as p_img:
                orig_img = cv2.cvtColor(np.array(p_img.convert("RGB")), cv2.COLOR_RGB2BGR)

        h, w = orig_img.shape[:2]
        heatmap_resized = cv2.resize(heatmap, (w, h))

        # 3. Convert heatmap to RGB colormap (JET color scheme)
        heatmap_uint8 = np.uint8(255 * heatmap_resized)
        colormap = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)

        # 4. Superimpose heatmap with original image
        overlay = cv2.addWeighted(orig_img, 1.0 - alpha, colormap, alpha, 0)

        # 5. Convert to Base64 data URLs
        _, buffer_overlay = cv2.imencode(".png", overlay)
        overlay_b64 = "data:image/png;base64," + base64.b64encode(buffer_overlay).decode("utf-8")

        _, buffer_heatmap = cv2.imencode(".png", colormap)
        heatmap_b64 = "data:image/png;base64," + base64.b64encode(buffer_heatmap).decode("utf-8")

        return overlay_b64, heatmap_b64

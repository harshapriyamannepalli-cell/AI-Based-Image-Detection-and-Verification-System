from PIL import Image
import numpy as np
import tensorflow as tf
from typing import Tuple, Dict, Any


class ImagePreprocessor:
    """
    Handles image validation, resizing, RGB conversion,
    and batch formatting for CNN prediction.
    Pixel values remain in standard [0, 255] range as the model's internal
    MobileNetV2 preprocessing layer performs normalization during inference,
    strictly mirroring the training data pipeline.
    """

    def __init__(self, target_size: Tuple[int, int] = (224, 224)):
        self.target_size = target_size

    def load_and_preprocess(
        self, image_path: str
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Loads an image, converts it to standard RGB, resizes it to target size (224x224),
        and formats it as a Float32 batch array [1, 224, 224, 3] in [0, 255].
        """

        with Image.open(image_path) as img:

            metadata = {
                "original_format": img.format,
                "original_mode": img.mode,
                "original_width": img.width,
                "original_height": img.height
            }

            # Convert image to standard 3-channel RGB (removes alpha channel or palette indexing)
            rgb_image = img.convert("RGB")

            # Resize to the model's expected input size
            resized_image = rgb_image.resize(
                self.target_size,
                Image.Resampling.BILINEAR
            )

            # Convert image to float32 NumPy array in range [0.0, 255.0]
            img_array = np.array(
                resized_image,
                dtype=np.float32
            )

            # Add batch dimension -> Shape: [1, 224, 224, 3]
            batch_array = np.expand_dims(
                img_array,
                axis=0
            )

            return batch_array, metadata

    def get_image_dimensions(
        self, image_path: str
    ) -> Tuple[int, int]:
        """
        Returns the original image width and height.
        """

        with Image.open(image_path) as img:
            return img.width, img.height
import os
from typing import Dict, Any, Tuple
import numpy as np
from PIL import Image
from .preprocessor import ImagePreprocessor
from .model_loader import ModelLoader

class ModelNotReadyError(Exception):
    """Raised when inference is requested but no trained CNN model is loaded."""
    pass

class ImagePredictor:
    """
    Standard Deep Learning CNN AI Image Predictor:
    Uses trained MobileNetV2 Transfer Learning weights for classification.
    """
    def __init__(self):
        self.preprocessor = ImagePreprocessor(target_size=(224, 224))
        self.model_loader = ModelLoader()

    def get_status(self) -> Dict[str, Any]:
        """
        Check if the ML system is ready for live predictions.
        """
        return self.model_loader.get_model_status()

    def predict(self, image_path: str) -> Dict[str, Any]:
        """
        Executes end-to-end model inference on an input image:
        1. Validates and preprocesses image with Pillow and NumPy to [1, 224, 224, 3].
        2. Loads the trained MobileNetV2 CNN model.
        3. Executes forward pass inference.
        4. Calculates prediction class (REAL or AI_GENERATED) and confidence percentage.
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image path does not exist: {image_path}")

        # 1. Preprocess with Pillow & NumPy to [1, 224, 224, 3]
        batch_array, metadata = self.preprocessor.load_and_preprocess(image_path)

        # 2. Load model
        model = self.model_loader.load_model()
        if model is None:
            return {
                "is_ready": False,
                "prediction": "AWAITING_MODEL",
                "confidence_score": 0.0,
                "status_code": "MODEL_NOT_FOUND",
                "message": "Trained CNN model file was not found. Please run ml/train.py to generate model weights.",
                "image_metadata": metadata
            }

        # 3. Model forward pass (Sigmoid activation output [0.0, 1.0])
        raw_output = model.predict(batch_array, verbose=0)
        ai_probability = float(raw_output[0][0])
        ai_probability = min(max(ai_probability, 0.0001), 0.9999)

        # 4. Decision Rule:
        # Class 0: REAL (ai_probability < 0.50)
        # Class 1: AI_GENERATED (ai_probability >= 0.50)
        is_ai = ai_probability >= 0.50
        predicted_class = "AI_GENERATED" if is_ai else "REAL"

        # Confidence is calculated directly from the probability
        if is_ai:
            confidence = ai_probability * 100.0
        else:
            confidence = (1.0 - ai_probability) * 100.0

        confidence = round(confidence, 2)

        return {
            "is_ready": True,
            "prediction": predicted_class,
            "confidence_score": confidence,
            "raw_probability": round(ai_probability, 6),
            "status_code": "SUCCESS",
            "message": f"Successfully classified as {predicted_class} with {confidence}% confidence.",
            "image_metadata": metadata
        }

def predict_single_image(image_path: str) -> Dict[str, Any]:
    """
    Convenience function that accepts a single image path and returns:
    - predicted class ('REAL' or 'AI_GENERATED')
    - confidence score (float percentage e.g. 94.25)
    - raw probability
    """
    predictor = ImagePredictor()
    result = predictor.predict(image_path)
    return {
        "predicted_class": result.get("prediction"),
        "confidence_score": result.get("confidence_score"),
        "raw_probability": result.get("raw_probability"),
        "is_ready": result.get("is_ready"),
        "image_metadata": result.get("image_metadata")
    }

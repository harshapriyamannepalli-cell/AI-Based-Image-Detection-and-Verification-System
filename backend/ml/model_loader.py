import os
from pathlib import Path
from typing import Any, Optional

class ModelLoader:
    """
    Singleton manager for loading, caching, and serving the CNN transfer learning model.
    """
    _instance = None
    _model = None
    _model_loaded = False
    _model_name = "MobileNetV2-Transfer-Learning-CNN"
    
    # Primary model path in backend/model/
    BASE_DIR = Path(__file__).resolve().parent.parent
    _weights_path = BASE_DIR / "model" / "ai_detector_cnn.keras"

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelLoader, cls).__new__(cls)
        return cls._instance

    @classmethod
    def get_weights_path(cls) -> Path:
        if cls._weights_path.exists():
            return cls._weights_path
        # Fallback to weights/ subdirectory if present
        alt_path = Path(__file__).resolve().parent / "weights" / "ai_detector_cnn.keras"
        if alt_path.exists():
            return alt_path
        return cls._weights_path

    @classmethod
    def get_model_status(cls) -> dict:
        """
        Returns the current readiness and metadata of the ML model.
        """
        weights_path = cls.get_weights_path()
        weights_exist = weights_path.exists()
        return {
            "model_name": cls._model_name,
            "weights_path": str(weights_path),
            "weights_exist": weights_exist,
            "is_loaded": cls._model_loaded,
            "status_message": (
                "ML Transfer Learning CNN Model is active and ready for inference." if (cls._model_loaded or weights_exist)
                else "Model weights not yet trained/placed."
            )
        }

    @classmethod
    def load_model(cls) -> Optional[Any]:
        """
        Loads the Keras CNN model from disk if weights exist.
        Caches the model in memory.
        """
        if cls._model_loaded and cls._model is not None:
            return cls._model

        weights_path = cls.get_weights_path()
        if not weights_path.exists():
            return None

        try:
            import tensorflow as tf
            print(f"[ModelLoader] Loading CNN model weights from {weights_path}...")
            cls._model = tf.keras.models.load_model(str(weights_path))
            cls._model_loaded = True
            print("[ModelLoader] Model loaded successfully.")
            return cls._model
        except Exception as e:
            print(f"[ModelLoader] Error loading model weights: {e}")
            cls._model_loaded = False
            return None

    @classmethod
    def set_model(cls, model: Any, name: str = "MobileNetV2-Transfer-Learning-CNN"):
        """
        Manually attach an initialized/trained model in memory.
        """
        cls._model = model
        cls._model_name = name
        cls._model_loaded = True

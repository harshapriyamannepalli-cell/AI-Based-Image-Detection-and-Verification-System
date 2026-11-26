import os
from pathlib import Path
from typing import Any, Optional, Dict

class ModelLoader:
    """
    Singleton manager for loading, caching, and serving both
    MobileNetV2 (Baseline) and EfficientNetV2B0 (Advanced) models.
    """
    _instance = None
    _cached_models: Dict[str, Any] = {}
    
    BASE_DIR = Path(__file__).resolve().parent.parent
    MODEL_DIR = BASE_DIR / "model"
    
    MOBILENET_PATH = MODEL_DIR / "mobilenetv2_detector.keras"
    EFFICIENTNET_PATH = MODEL_DIR / "efficientnetv2_detector.keras"
    LEGACY_PATH = MODEL_DIR / "ai_detector_cnn.keras"

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelLoader, cls).__new__(cls)
            cls._cached_models = {}
        return cls._instance

    @classmethod
    def get_model_path(cls, model_name: str = "efficientnetv2") -> Path:
        name_clean = model_name.lower().strip()
        if "mobilenet" in name_clean:
            if cls.MOBILENET_PATH.exists():
                return cls.MOBILENET_PATH
            return cls.LEGACY_PATH
        else:
            if cls.EFFICIENTNET_PATH.exists():
                return cls.EFFICIENTNET_PATH
            # Fallback to mobilenet or legacy if efficientnet not yet available
            if cls.MOBILENET_PATH.exists():
                return cls.MOBILENET_PATH
            return cls.LEGACY_PATH

    @classmethod
    def get_model_status(cls) -> Dict[str, Any]:
        """
        Returns status and availability of both baseline and advanced models.
        """
        mobilenet_available = cls.MOBILENET_PATH.exists() or cls.LEGACY_PATH.exists()
        efficientnet_available = cls.EFFICIENTNET_PATH.exists()

        return {
            "default_model": "EfficientNetV2B0 (Advanced)",
            "model_name": "EfficientNetV2B0 (Advanced)",
            "weights_exist": mobilenet_available or efficientnet_available,
            "models_available": {
                "mobilenetv2": {
                    "name": "MobileNetV2 (Baseline)",
                    "weights_exist": mobilenet_available,
                    "is_loaded": "mobilenetv2" in cls._cached_models,
                    "path": str(cls.MOBILENET_PATH if cls.MOBILENET_PATH.exists() else cls.LEGACY_PATH)
                },
                "efficientnetv2": {
                    "name": "EfficientNetV2B0 (Advanced)",
                    "weights_exist": efficientnet_available,
                    "is_loaded": "efficientnetv2" in cls._cached_models,
                    "path": str(cls.EFFICIENTNET_PATH)
                }
            },
            "is_loaded": len(cls._cached_models) > 0,
            "status_message": (
                "Deep Learning Transfer Learning models are active and ready for inference."
                if (mobilenet_available or efficientnet_available)
                else "Model weights not yet trained."
            )
        }

    @classmethod
    def load_model(cls, model_name: str = "efficientnetv2") -> Optional[Any]:
        """
        Loads the specified Keras model from disk and caches it in memory.
        """
        key = "mobilenetv2" if "mobilenet" in model_name.lower() else "efficientnetv2"
        
        if key in cls._cached_models and cls._cached_models[key] is not None:
            return cls._cached_models[key]

        target_path = cls.get_model_path(key)
        if not target_path.exists():
            # Try other available model as fallback
            target_path = cls.get_model_path("mobilenetv2" if key == "efficientnetv2" else "efficientnetv2")
            if not target_path.exists():
                return None

        try:
            import tensorflow as tf
            print(f"[ModelLoader] Loading model '{key}' from {target_path.name}...")
            loaded_model = tf.keras.models.load_model(str(target_path))
            cls._cached_models[key] = loaded_model
            print(f"[ModelLoader] Successfully loaded and cached {key}.")
            return loaded_model
        except Exception as e:
            print(f"[ModelLoader] Error loading model {key}: {e}")
            return None

    @classmethod
    def clear_cache(cls):
        """Clears cached models in memory."""
        cls._cached_models.clear()

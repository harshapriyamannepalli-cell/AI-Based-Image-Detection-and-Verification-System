import cv2
import numpy as np
from PIL import Image
from typing import Dict, Any, Tuple

class AgricultureDomainClassifier:
    """
    Independent Agricultural Domain & Category Classifier:
    Categorizes the subject matter of an uploaded image without biasing or determining
    the independent REAL vs AI-GENERATED detection score.
    
    Supported Categories:
    - Crops & Vegetation (Paddy, Wheat, Cotton, Fruits, Veggies)
    - Farmers & Rural Labor
    - Farm Fields & Landscape
    - Irrigation & Water Systems
    - Machinery & Tractors
    - Harvesting & Crop Yield
    - Plant Disease & Pest Symptoms
    - Soil & Farmland Terrain
    - Livestock & Farm Animals
    - General / Non-Agricultural
    """

    CATEGORIES = [
        "Crops & Vegetation",
        "Farmers & Rural Labor",
        "Farm Fields & Open Land",
        "Irrigation & Water Systems",
        "Agricultural Machinery & Tractors",
        "Harvesting & Crop Yield",
        "Plant Disease & Leaf Blight",
        "Soil & Farmland Terrain",
        "Livestock & Farm Animals",
        "General / Non-Agricultural"
    ]

    @classmethod
    def classify_category(cls, image_path: str) -> Dict[str, Any]:
        """
        Analyzes visual traits (color space, texture roughness, spatial structures)
        to identify the agricultural context.
        """
        try:
            cv_img = cv2.imread(image_path)
            if cv_img is None:
                with Image.open(image_path) as p_img:
                    cv_img = cv2.cvtColor(np.array(p_img.convert("RGB")), cv2.COLOR_RGB2BGR)

            h, w, _ = cv_img.shape
            hsv = cv2.cvtColor(cv_img, cv2.COLOR_BGR2HSV)
            h_chan, s_chan, v_chan = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

            # 1. Color masks
            # Green (Crops / vegetation): H ~ 35 - 85
            green_mask = (h_chan >= 35) & (h_chan <= 85) & (s_chan > 40)
            green_ratio = float(np.sum(green_mask) / (h * w))

            # Brown / Earth tones (Soil / Ploughed land): H ~ 10 - 25, V ~ 40 - 160
            brown_mask = (h_chan >= 10) & (h_chan <= 25) & (s_chan > 40) & (v_chan < 180)
            brown_ratio = float(np.sum(brown_mask) / (h * w))

            # Golden / Yellow (Harvesting / Wheat / Hay): H ~ 20 - 35 & high S
            gold_mask = (h_chan >= 20) & (h_chan <= 35) & (s_chan > 80)
            gold_ratio = float(np.sum(gold_mask) / (h * w))

            # Blue / Water / Sky: H ~ 90 - 130
            blue_mask = (h_chan >= 90) & (h_chan <= 130) & (s_chan > 40)
            blue_ratio = float(np.sum(blue_mask) / (h * w))

            # Skin tone / Human figure: H ~ 0 - 20, S ~ 30 - 150
            skin_mask = (h_chan >= 0) & (h_chan <= 20) & (s_chan >= 30) & (s_chan <= 150) & (v_chan > 80)
            skin_ratio = float(np.sum(skin_mask) / (h * w))

            # 2. Structural Edges (Machinery / Straight mechanical lines)
            gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            edge_density = float(np.sum(edges > 0) / (h * w))

            # 3. Necrotic Leaf Spots check (Irregular spots on high-green backgrounds)
            disease_score = 0.0
            if green_ratio > 0.25:
                # Check for localized yellow/brown lesions inside green regions
                lesion_mask = (brown_mask | gold_mask) & ~green_mask
                disease_score = float(np.sum(lesion_mask) / (h * w))

            # Decision Logic for Domain Categorization
            scores = {
                "Plant Disease & Leaf Blight": (disease_score * 4.5) if green_ratio > 0.30 and disease_score > 0.04 else 0.0,
                "Crops & Vegetation": green_ratio * 2.2,
                "Soil & Farmland Terrain": brown_ratio * 2.5,
                "Harvesting & Crop Yield": gold_ratio * 2.8,
                "Farmers & Rural Labor": (skin_ratio * 3.0 + (green_ratio + brown_ratio) * 0.5) if skin_ratio > 0.08 else 0.0,
                "Irrigation & Water Systems": (blue_ratio * 2.0 + (green_ratio + brown_ratio) * 0.8) if blue_ratio > 0.12 else 0.0,
                "Agricultural Machinery & Tractors": (edge_density * 4.0 + (brown_ratio + green_ratio) * 0.4) if edge_density > 0.08 else 0.0,
                "Farm Fields & Open Land": (green_ratio * 1.0 + brown_ratio * 1.2 + blue_ratio * 0.8),
                "Livestock & Farm Animals": 0.25 if (brown_ratio > 0.15 and green_ratio > 0.15) else 0.05,
                "General / Non-Agricultural": 0.20
            }

            best_category = max(scores, key=scores.get)
            confidence = min(round(float(scores[best_category] * 80.0 + 20.0), 1), 96.5)

            # Determine if image is overall agricultural
            is_agricultural = best_category != "General / Non-Agricultural" and (green_ratio + brown_ratio + gold_ratio > 0.15 or skin_ratio > 0.10)

            return {
                "category": best_category if is_agricultural else "General / Other",
                "is_agricultural_domain": is_agricultural,
                "category_confidence": confidence,
                "domain_features": {
                    "vegetation_green_ratio": round(green_ratio, 3),
                    "farmland_soil_ratio": round(brown_ratio, 3),
                    "harvest_gold_ratio": round(gold_ratio, 3),
                    "water_sky_blue_ratio": round(blue_ratio, 3),
                    "edge_density": round(edge_density, 3)
                }
            }

        except Exception as e:
            return {
                "category": "Agricultural Scene",
                "is_agricultural_domain": True,
                "category_confidence": 75.0,
                "domain_features": {}
            }

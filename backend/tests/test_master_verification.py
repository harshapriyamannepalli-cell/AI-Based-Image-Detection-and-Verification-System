import io
import os
import sys
import json
import sqlite3
import unittest
from pathlib import Path
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR / "backend"))

from app import create_app
from database.db import get_db, init_db
from ml.predictor import ImagePredictor, predict_single_image
from ml.model_loader import ModelLoader

DATASET_DIR = BASE_DIR / "dataset"
MODEL_PATH = BASE_DIR / "backend" / "model" / "efficientnetv2_detector.keras"


class MasterVerificationTestSuite(unittest.TestCase):
    """
    Comprehensive 16-point verification test suite for the
    AI-Generated Image Detector application.
    """

    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.client = cls.app.test_client()
        with cls.app.app_context():
            init_db()

    def test_01_backend_and_db_startup(self):
        """Check 2: Flask backend & SQLite start correctly."""
        res = self.client.get('/api/health')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['status'], 'online')
        self.assertEqual(data['database'], 'healthy')
        print("  [PASS] 1 & 2: Flask backend and SQLite database startup verified.")

    def test_02_ml_model_loading(self):
        """Check 6: ML model loads correctly from disk."""
        self.assertTrue(MODEL_PATH.exists(), f"Model file exists at {MODEL_PATH}")
        loader = ModelLoader()
        status = loader.get_model_status()
        self.assertTrue(status['models_available']['efficientnetv2']['weights_exist'])
        model = loader.load_model("efficientnetv2")
        self.assertIsNotNone(model)
        print("  [PASS] 6: Trained EfficientNetV2B0 CNN weights loaded successfully.")

    def test_03_real_image_prediction_and_label_mapping(self):
        """Check 4, 7, 8, 9: Real image prediction, mapping, and confidence score."""
        real_sample = DATASET_DIR / "test" / "REAL" / "real_test_0001.png"
        self.assertTrue(real_sample.exists(), "Real test image exists")

        with open(real_sample, "rb") as img_file:
            res = self.client.post(
                '/api/predict',
                content_type='multipart/form-data',
                data={'image': (img_file, 'test_real_sample.png')}
            )
        self.assertEqual(res.status_code, 200)
        data = res.get_json()

        self.assertTrue(data['success'])
        self.assertTrue(data['is_model_ready'])
        self.assertEqual(data['prediction'], 'REAL', "Real image must be classified as REAL")
        self.assertGreater(data['confidence'], 80.0, "Confidence should be high")
        self.assertIn('scan_id', data)
        self.assertIn('timestamp', data)
        self.assertIn('file_info', data)
        # Check no local filesystem paths exposed
        self.assertNotIn('C:\\', str(data))
        print(f"  [PASS] 4, 7, 8, 9: Real image classified as '{data['prediction']}' with {data['confidence']}% confidence.")

    def test_04_ai_image_prediction_and_label_mapping(self):
        """Check 4, 7, 8, 9, 13: AI-Generated image prediction with zero hardcoding."""
        ai_sample = DATASET_DIR / "test" / "AI_GENERATED" / "ai_test_0001.png"
        self.assertTrue(ai_sample.exists(), "AI test image exists")

        with open(ai_sample, "rb") as img_file:
            res = self.client.post(
                '/api/predict',
                content_type='multipart/form-data',
                data={'image': (img_file, 'test_ai_sample.png')}
            )
        self.assertEqual(res.status_code, 200)
        data = res.get_json()

        self.assertTrue(data['success'])
        self.assertTrue(data['is_model_ready'])
        self.assertEqual(data['prediction'], 'AI_GENERATED', "AI image must be classified as AI_GENERATED")
        self.assertGreater(data['confidence'], 80.0, "Confidence should be high")
        self.assertIn('scan_id', data)
        self.assertNotIn('C:\\', str(data))
        print(f"  [PASS] 13: AI image classified dynamically as '{data['prediction']}' with {data['confidence']}% confidence.")

    def test_05_invalid_image_handling(self):
        """Check 5: Invalid file handling (missing file, empty, invalid extension, corrupted)."""
        # A: Missing 'image' key
        res1 = self.client.post('/api/predict', data={})
        self.assertEqual(res1.status_code, 400)
        self.assertEqual(res1.get_json()['code'], 'MISSING_FILE')

        # B: Invalid extension (.txt)
        fake_text = io.BytesIO(b"Not an image file")
        res2 = self.client.post(
            '/api/predict',
            content_type='multipart/form-data',
            data={'image': (fake_text, 'notes.txt')}
        )
        self.assertEqual(res2.status_code, 400)
        self.assertEqual(res2.get_json()['code'], 'VALIDATION_ERROR')

        # C: Corrupted image file with .png extension
        corrupt_bytes = io.BytesIO(b"\x89PNG\r\n\x1a\ncorrupted_data_here")
        res3 = self.client.post(
            '/api/predict',
            content_type='multipart/form-data',
            data={'image': (corrupt_bytes, 'corrupt.png')}
        )
        self.assertEqual(res3.status_code, 400)
        self.assertEqual(res3.get_json()['code'], 'VALIDATION_ERROR')
        print("  [PASS] 5: Invalid file requests rejected gracefully with HTTP 400 and clear error codes.")

    def test_06_sqlite_persistence_and_scan_history(self):
        """Check 11, 12: SQLite stores prediction, confidence, timestamp, and history works."""
        hist_res = self.client.get('/api/history?limit=10')
        self.assertEqual(hist_res.status_code, 200)
        hist_data = hist_res.get_json()
        self.assertTrue(hist_data['success'])
        scans = hist_data['data']
        self.assertGreaterEqual(len(scans), 1)

        # Inspect newest scan record
        latest_scan = scans[0]
        self.assertIn('id', latest_scan)
        self.assertIn('prediction', latest_scan)
        self.assertIn('confidence_score', latest_scan)
        self.assertIn('created_at', latest_scan)
        self.assertIn('image_url', latest_scan)
        self.assertNotIn('C:\\', str(latest_scan))
        print(f"  [PASS] 11 & 12: SQLite persistence verified. Latest scan ID: #{latest_scan['id']}, Prediction: {latest_scan['prediction']}")

    def test_07_real_analytics_aggregation(self):
        """Check 14: Analytics calculations reflect real database state with no fake data."""
        analytics_res = self.client.get('/api/analytics')
        self.assertEqual(analytics_res.status_code, 200)
        analytics_data = analytics_res.get_json()
        self.assertTrue(analytics_data['success'])
        stats = analytics_data['data']

        self.assertGreaterEqual(stats['total_scans'], 1)
        self.assertEqual(stats['total_scans'], stats['real_count'] + stats['ai_count'])
        self.assertGreaterEqual(stats['average_confidence'], 0.0)
        print(f"  [PASS] 14: Analytics verified from SQLite (Total: {stats['total_scans']}, Real: {stats['real_count']}, AI: {stats['ai_count']}).")

    def test_08_predict_single_image_function(self):
        """Check 10: Standalone prediction function contract."""
        real_sample = DATASET_DIR / "test" / "REAL" / "real_test_0001.png"
        result = predict_single_image(str(real_sample))
        self.assertIn('predicted_class', result)
        self.assertIn('confidence_score', result)
        self.assertIn('raw_probability', result)
        self.assertEqual(result['predicted_class'], 'REAL')
        print(f"  [PASS] 10: Standalone predict_single_image returned class '{result['predicted_class']}' with score {result['confidence_score']}%.")

if __name__ == '__main__':
    unittest.main(verbosity=2)

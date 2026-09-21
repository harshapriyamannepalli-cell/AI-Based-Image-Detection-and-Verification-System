import io
import os
import unittest
from pathlib import Path
from PIL import Image

from app import create_app
from database.db import init_db

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATASET_DIR = BASE_DIR / "dataset"

class TestEndToEndPipeline(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()
        with self.app.app_context():
            init_db()

    def test_complete_prediction_and_history_flow(self):
        # 1. Test Health Check
        health_res = self.client.get('/api/health')
        self.assertEqual(health_res.status_code, 200)
        health_data = health_res.get_json()
        self.assertEqual(health_data['status'], 'online')
        self.assertEqual(health_data['database'], 'healthy')
        self.assertTrue(health_data['ml_engine']['weights_exist'])

        # 2. Test Real Image Classification
        real_sample_path = DATASET_DIR / "test" / "REAL" / "real_test_0001.png"
        self.assertTrue(real_sample_path.exists(), "Real test sample exists")
        
        with open(real_sample_path, "rb") as f:
            real_res = self.client.post(
                '/api/predict',
                content_type='multipart/form-data',
                data={'image': (f, 'real_camera_sample.png')}
            )
        self.assertEqual(real_res.status_code, 200)
        real_data = real_res.get_json()
        self.assertTrue(real_data['success'])
        self.assertTrue(real_data['is_model_ready'])
        self.assertEqual(real_data['prediction'], 'REAL')
        self.assertGreater(real_data['confidence'], 90.0)
        self.assertIn('scan_id', real_data)
        self.assertNotIn('C:\\', str(real_data))  # Verify no host path leaked
        real_scan_id = real_data['scan_id']

        # 3. Test AI-Generated Image Classification
        ai_sample_path = DATASET_DIR / "test" / "AI_GENERATED" / "ai_test_0001.png"
        self.assertTrue(ai_sample_path.exists(), "AI test sample exists")
        
        with open(ai_sample_path, "rb") as f:
            ai_res = self.client.post(
                '/api/predict',
                content_type='multipart/form-data',
                data={'image': (f, 'ai_diffusion_sample.png')}
            )
        self.assertEqual(ai_res.status_code, 200)
        ai_data = ai_res.get_json()
        self.assertTrue(ai_data['success'])
        self.assertTrue(ai_data['is_model_ready'])
        self.assertEqual(ai_data['prediction'], 'AI_GENERATED')
        self.assertGreater(ai_data['confidence'], 90.0)
        self.assertIn('scan_id', ai_data)
        self.assertNotIn('C:\\', str(ai_data))
        ai_scan_id = ai_data['scan_id']

        # 4. Test Scan History Retrieval from SQLite
        hist_res = self.client.get('/api/history')
        self.assertEqual(hist_res.status_code, 200)
        hist_data = hist_res.get_json()
        self.assertTrue(hist_data['success'])
        self.assertGreaterEqual(len(hist_data['data']), 2)
        
        # Verify scan records in history
        history_ids = [s['id'] for s in hist_data['data']]
        self.assertIn(real_scan_id, history_ids)
        self.assertIn(ai_scan_id, history_ids)

        # 5. Test Analytics Aggregation
        analytics_res = self.client.get('/api/analytics')
        self.assertEqual(analytics_res.status_code, 200)
        analytics_data = analytics_res.get_json()
        self.assertTrue(analytics_data['success'])
        stats = analytics_data['data']
        self.assertGreaterEqual(stats['total_scans'], 2)
        self.assertGreaterEqual(stats['real_count'], 1)
        self.assertGreaterEqual(stats['ai_count'], 1)
        self.assertGreater(stats['average_confidence'], 0.0)

        # 6. Test Single Scan Record & Deletion
        single_res = self.client.get(f'/api/history/{real_scan_id}')
        self.assertEqual(single_res.status_code, 200)
        single_data = single_res.get_json()
        self.assertEqual(single_data['data']['prediction'], 'REAL')

        del_res = self.client.delete(f'/api/history/{real_scan_id}')
        self.assertEqual(del_res.status_code, 200)

        # Verify deletion in history
        del_check = self.client.get(f'/api/history/{real_scan_id}')
        self.assertEqual(del_check.status_code, 404)

if __name__ == '__main__':
    unittest.main()

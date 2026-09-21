import io
import unittest
from PIL import Image
from app import create_app
from database.db import init_db

class TestBackendEndpoints(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()
        with self.app.app_context():
            init_db()

    def test_health_check(self):
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data.get('status'), 'online')
        self.assertEqual(data.get('database'), 'healthy')
        self.assertIn('ml_engine', data)

    def test_ml_status(self):
        response = self.client.get('/api/ml/status')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('model_name', data)
        self.assertIn('status_message', data)

    def test_analytics(self):
        response = self.client.get('/api/analytics')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data.get('success'))
        self.assertIn('total_scans', data['data'])

    def test_history(self):
        response = self.client.get('/api/history')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data.get('success'))
        self.assertIsInstance(data['data'], list)

    def test_predict_endpoint_with_image(self):
        # Create a test RGB image in memory using Pillow
        img = Image.new('RGB', (100, 100), color=(73, 109, 137))
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)

        response = self.client.post(
            '/api/predict',
            content_type='multipart/form-data',
            data={'image': (img_bytes, 'sample_test_image.jpg')}
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data.get('success'))
        self.assertIn('file_info', data)
        self.assertEqual(data['file_info']['width'], 100)
        self.assertEqual(data['file_info']['height'], 100)
        # ML model in skeleton stage indicates model status cleanly without faking
        self.assertIn('is_model_ready', data)

if __name__ == '__main__':
    unittest.main()

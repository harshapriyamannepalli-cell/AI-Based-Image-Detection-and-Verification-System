import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from ml.predictor import ImagePredictor

predictor = ImagePredictor()

uploads_dir = BASE_DIR / "uploads"
files = list(uploads_dir.glob("*.*"))
print(f"Total uploaded files: {len(files)}")
print("=" * 70)

for f in files[-15:]:
    res = predictor.predict(str(f))
    print(f"File: {f.name:<25} -> Pred: {res['prediction']:<12} | Conf: {res['confidence_score']}% | Prob: {res['raw_probability']:.4f}")

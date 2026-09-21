import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from ml.predictor import ImagePredictor

predictor = ImagePredictor()

print("=" * 70)
print("  COMPREHENSIVE MODEL EVALUATION ON REAL & AI SAMPLES")
print("=" * 70)

uploads_dir = BASE_DIR / "uploads"
scratch_dir = BASE_DIR / "scratch"

test_items = [
    ("Handmade Poster (#38)", uploads_dir / "scan_36a8be0af5dd.png", "REAL"),
    ("Screenshot (#39)", uploads_dir / "scan_b1a61dabf7cf.png", "REAL"),
    ("Real Camera Photo", uploads_dir / "scan_e993a46360e5.jpg", "REAL"),
    ("Cybernetic AI Avatar", scratch_dir / "user_cyber_ai_sample.png", "AI_GENERATED"),
    ("Realistic Diffusion Image", scratch_dir / "realistic_diffusion_test.png", "AI_GENERATED"),
    ("Synthetic AI Sample", scratch_dir / "ai_diffusion_sample.png", "AI_GENERATED"),
]

for label, p, expected in test_items:
    if p.exists():
        res = predictor.predict(str(p))
        is_correct = "[PASS]" if res["prediction"] == expected else "[FAIL]"
        print(f"{is_correct:<7} {label:<26} -> Predicted: {res['prediction']:<12} (Conf: {res['confidence_score']}%, Prob: {res['raw_probability']:.4f}) | Expected: {expected}")
    else:
        print(f"[SKIP]  {label}: File not found at {p}")

print("\n--- 5 Real Test Dataset Samples ---")
test_real_dir = BASE_DIR.parent / "dataset" / "test" / "REAL"
for p in sorted(list(test_real_dir.glob("*.png")))[:5]:
    res = predictor.predict(str(p))
    print(f"  {p.name} -> {res['prediction']:<12} (Conf: {res['confidence_score']}%, Prob: {res['raw_probability']:.4f})")

print("\n--- 5 AI Test Dataset Samples ---")
test_ai_dir = BASE_DIR.parent / "dataset" / "test" / "AI_GENERATED"
for p in sorted(list(test_ai_dir.glob("*.png")))[:5]:
    res = predictor.predict(str(p))
    print(f"  {p.name} -> {res['prediction']:<12} (Conf: {res['confidence_score']}%, Prob: {res['raw_probability']:.4f})")

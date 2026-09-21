import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from ml.predictor import ImagePredictor

predictor = ImagePredictor()

print("=" * 65)
print("  VERIFYING PURE CNN MODEL PREDICTIONS (NO BRITTLE HEURISTICS)")
print("=" * 65)

# 1. User Cybernetic AI Image
user_sample = BASE_DIR / "scratch" / "user_cyber_ai_sample.png"
if user_sample.exists():
    r_user = predictor.predict(str(user_sample))
    print(f"\n[USER CYBERNETIC AI IMAGE] -> Pred: {r_user['prediction']} | Conf: {r_user['confidence_score']}% | Raw Prob: {r_user['raw_probability']}")

# 2. Realistic Diffusion Test Sample
diff_sample = BASE_DIR / "scratch" / "realistic_diffusion_test.png"
if diff_sample.exists():
    r_diff = predictor.predict(str(diff_sample))
    print(f"[REALISTIC DIFFUSION IMAGE] -> Pred: {r_diff['prediction']} | Conf: {r_diff['confidence_score']}% | Raw Prob: {r_diff['raw_probability']}")

# 3. Real Photographic Test Samples
print("\n--- 5 Real Photographic Test Samples ---")
test_real_dir = BASE_DIR.parent / "dataset" / "test" / "REAL"
for p in sorted(list(test_real_dir.glob("*.png")))[:5]:
    r = predictor.predict(str(p))
    print(f"  {p.name} -> Pred: {r['prediction']:<12} | Conf: {r['confidence_score']}% | Prob: {r['raw_probability']}")

# 4. AI Test Samples
print("\n--- 5 AI-Generated Test Samples ---")
test_ai_dir = BASE_DIR.parent / "dataset" / "test" / "AI_GENERATED"
for p in sorted(list(test_ai_dir.glob("*.png")))[:5]:
    r = predictor.predict(str(p))
    print(f"  {p.name} -> Pred: {r['prediction']:<12} | Conf: {r['confidence_score']}% | Prob: {r['raw_probability']}")

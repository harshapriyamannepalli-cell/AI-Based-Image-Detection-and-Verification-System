import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).resolve().parent / "backend"))

from ml.train import train_single_architecture

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Train AI Detector Models (EfficientNetV2B0 Advanced & MobileNetV2)")
    parser.add_argument("--model", type=str, default="efficientnetv2", choices=["efficientnetv2", "mobilenetv2", "all"], help="Model architecture to train")
    parser.add_argument("--stage1_epochs", type=int, default=5, help="Epochs for Stage 1 (Frozen Base)")
    parser.add_argument("--stage2_epochs", type=int, default=5, help="Epochs for Stage 2 (Fine-tuning)")
    parser.add_argument("--batch_size", type=int, default=16, help="Batch size")
    args = parser.parse_args()

    if args.model == "all":
        train_single_architecture(model_type="mobilenetv2", stage1_epochs=args.stage1_epochs, stage2_epochs=args.stage2_epochs, batch_size=args.batch_size)
        train_single_architecture(model_type="efficientnetv2", stage1_epochs=args.stage1_epochs, stage2_epochs=args.stage2_epochs, batch_size=args.batch_size)
    else:
        train_single_architecture(model_type=args.model, stage1_epochs=args.stage1_epochs, stage2_epochs=args.stage2_epochs, batch_size=args.batch_size)

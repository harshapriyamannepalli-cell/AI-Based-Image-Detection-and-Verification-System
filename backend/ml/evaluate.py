import json
import sys
from pathlib import Path

# Add backend directory to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tensorflow as tf
from sklearn.metrics import confusion_matrix, classification_report, accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

from ml.data_loader import load_datasets

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "model" / "ai_detector_cnn.keras"
MODEL_DIR = BASE_DIR / "model"

def plot_confusion_matrix(cm, class_names, save_path):
    """
    Renders and saves an academic confusion matrix heatmap.
    """
    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(cm, interpolation="nearest", cmap=plt.cm.Blues)
    ax.figure.colorbar(im, ax=ax)

    ax.set(
        xticks=np.arange(cm.shape[1]),
        yticks=np.arange(cm.shape[0]),
        xticklabels=class_names,
        yticklabels=class_names,
        title="Confusion Matrix (AI Image Detector)",
        ylabel="True Label (Ground Truth)",
        xlabel="Predicted Label"
    )

    plt.setp(ax.get_xticklabels(), rotation=0, ha="center", fontsize=10, fontweight="bold")
    plt.setp(ax.get_yticklabels(), fontsize=10, fontweight="bold")

    # Loop over data dimensions and create text annotations
    thresh = cm.max() / 2.0 if cm.max() > 0 else 1.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(
                j, i, format(cm[i, j], "d"),
                ha="center", va="center",
                color="white" if cm[i, j] > thresh else "black",
                fontsize=14, fontweight="bold"
            )

    fig.tight_layout()
    plt.savefig(save_path, dpi=300)
    plt.close()
    print(f"[Evaluation] Confusion matrix figure saved to {save_path}")

def evaluate_model():
    """
    Runs comprehensive quantitative evaluation on the hold-out test dataset.
    """
    print("=" * 60)
    print("  AI IMAGE DETECTOR - MODEL EVALUATION & METRICS")
    print("=" * 60)

    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model file not found at {MODEL_PATH}. Please run training first.")

    # 1. Load model
    print(f"[Evaluation] Loading model from {MODEL_PATH}...")
    model = tf.keras.models.load_model(str(MODEL_PATH))

    # 2. Load test dataset
    _, _, test_ds, class_names = load_datasets()

    # Extract all true labels and predicted probabilities
    y_true = []
    y_pred_probs = []

    for images, labels in test_ds:
        preds = model.predict(images, verbose=0)
        y_true.extend(labels.numpy().flatten())
        y_pred_probs.extend(preds.flatten())

    y_true = np.array(y_true)
    y_pred_probs = np.array(y_pred_probs)
    y_pred = (y_pred_probs >= 0.5).astype(int)

    # 3. Compute Metrics
    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, zero_division=0)
    rec = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    cm = confusion_matrix(y_true, y_pred)
    
    try:
        roc_auc = roc_auc_score(y_true, y_pred_probs)
    except Exception:
        roc_auc = 0.0

    tn, fp, fn, tp = cm.ravel() if cm.size == 4 else (0, 0, 0, 0)
    specificity = (tn / (tn + fp)) if (tn + fp) > 0 else 0.0

    report = classification_report(y_true, y_pred, target_names=class_names, output_dict=True)

    metrics = {
        "accuracy": round(float(acc) * 100.0, 2),
        "precision": round(float(prec) * 100.0, 2),
        "recall": round(float(rec) * 100.0, 2),
        "f1_score": round(float(f1) * 100.0, 2),
        "specificity": round(float(specificity) * 100.0, 2),
        "roc_auc": round(float(roc_auc), 4),
        "confusion_matrix": {
            "true_negatives_real": int(tn),
            "false_positives_ai": int(fp),
            "false_negatives_real": int(fn),
            "true_positives_ai": int(tp)
        },
        "total_test_samples": len(y_true),
        "decision_threshold": 0.50,
        "classification_report": report
    }

    # 4. Print Summary
    print("\n--- Model Evaluation Summary ---")
    print(f"Test Accuracy : {metrics['accuracy']}%")
    print(f"Precision     : {metrics['precision']}%")
    print(f"Recall        : {metrics['recall']}%")
    print(f"F1-Score      : {metrics['f1_score']}%")
    print(f"Specificity   : {metrics['specificity']}%")
    print(f"ROC-AUC       : {metrics['roc_auc']}")
    print(f"\nConfusion Matrix:\n{cm}")
    print(f"  [TN={tn}, FP={fp}]")
    print(f"  [FN={fn}, TP={tp}]")

    # 5. Save Artifacts
    cm_plot_path = MODEL_DIR / "confusion_matrix.png"
    plot_confusion_matrix(cm, class_names, cm_plot_path)

    metrics_json_path = MODEL_DIR / "evaluation_metrics.json"
    with open(metrics_json_path, "w") as f:
        json.dump(metrics, f, indent=2)
    print(f"[Evaluation] Metrics saved to {metrics_json_path}")

    return metrics

if __name__ == "__main__":
    evaluate_model()

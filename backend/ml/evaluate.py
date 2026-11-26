import json
import os
import sys
import time
from pathlib import Path

# Add backend directory to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tensorflow as tf
from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score
)

from ml.data_loader import load_datasets, load_community_test_dataset

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "model"
DATASET_DIR = BASE_DIR.parent / "dataset"

EFFICIENTNET_PATH = MODEL_DIR / "efficientnetv2_detector.keras"
MOBILENET_PATH = MODEL_DIR / "mobilenetv2_detector.keras"
LEGACY_PATH = MODEL_DIR / "ai_detector_cnn.keras"

def plot_confusion_matrix(cm, class_names, title, save_path):
    """
    Renders and saves a clean confusion matrix heatmap.
    """
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    im = ax.imshow(cm, interpolation="nearest", cmap=plt.cm.Blues)
    ax.figure.colorbar(im, ax=ax)

    ax.set(
        xticks=np.arange(cm.shape[1]),
        yticks=np.arange(cm.shape[0]),
        xticklabels=class_names,
        yticklabels=class_names,
        title=title,
        ylabel="True Label (Ground Truth)",
        xlabel="Predicted Label"
    )

    plt.setp(ax.get_xticklabels(), rotation=0, ha="center", fontsize=10, fontweight="bold")
    plt.setp(ax.get_yticklabels(), fontsize=10, fontweight="bold")

    thresh = cm.max() / 2.0 if cm.max() > 0 else 1.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(
                j, i, format(cm[i, j], "d"),
                ha="center", va="center",
                color="white" if cm[i, j] > thresh else "black",
                fontsize=13, fontweight="bold"
            )

    fig.tight_layout()
    plt.savefig(save_path, dpi=250)
    plt.close()
    print(f"[Evaluation] Confusion matrix saved to: {save_path}")

def run_dataset_inference(model, dataset):
    """
    Executes batched inference and calculates latency and predictions.
    """
    y_true = []
    y_pred_probs = []
    sample_images = []
    inference_times = []

    for images, labels in dataset:
        t0 = time.time()
        preds = model.predict(images, verbose=0)
        t1 = time.time()

        batch_sz = len(images)
        per_img_ms = ((t1 - t0) / batch_sz) * 1000.0
        inference_times.append(per_img_ms)

        y_true.extend(labels.numpy().flatten())
        y_pred_probs.extend(preds.flatten())
        
        if len(sample_images) < 10:
            for idx in range(min(len(images), 10 - len(sample_images))):
                sample_images.append({
                    "true_label": int(labels.numpy().flatten()[idx]),
                    "pred_prob": float(preds.flatten()[idx]),
                    "pred_label": 1 if float(preds.flatten()[idx]) >= 0.5 else 0
                })

    y_true = np.array(y_true)
    y_pred_probs = np.array(y_pred_probs)
    y_pred = (y_pred_probs >= 0.5).astype(int)

    return y_true, y_pred, y_pred_probs, inference_times, sample_images

def compute_metrics(y_true, y_pred, y_pred_probs, inference_times, class_names, test_name: str):
    """
    Calculates empirical metrics without fabrication.
    """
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
    fp_rate = (fp / (fp + tn)) if (fp + tn) > 0 else 0.0
    fn_rate = (fn / (fn + tp)) if (fn + tp) > 0 else 0.0
    avg_latency = round(float(np.mean(inference_times)), 2)

    report = classification_report(y_true, y_pred, target_names=class_names, output_dict=True)

    return {
        "dataset_name": test_name,
        "total_samples": len(y_true),
        "accuracy": round(float(acc) * 100.0, 2),
        "precision": round(float(prec) * 100.0, 2),
        "recall": round(float(rec) * 100.0, 2),
        "f1_score": round(float(f1) * 100.0, 2),
        "specificity": round(float(specificity) * 100.0, 2),
        "false_positive_rate": round(float(fp_rate) * 100.0, 2),
        "false_negative_rate": round(float(fn_rate) * 100.0, 2),
        "roc_auc": round(float(roc_auc), 4),
        "avg_inference_latency_ms": avg_latency,
        "confusion_matrix": {
            "true_negatives_real": int(tn),
            "false_positives_ai": int(fp),
            "false_negatives_real": int(fn),
            "true_positives_ai": int(tp)
        },
        "classification_report": report
    }

def evaluate_all():
    """
    Evaluates EfficientNetV2B0 model on both standard test split and community test set.
    """
    print("=" * 70)
    print("  VERUSCAN AI: COMPREHENSIVE MODEL EVALUATION")
    print("=" * 70)

    model_path = EFFICIENTNET_PATH if EFFICIENTNET_PATH.exists() else LEGACY_PATH
    if not model_path.exists():
        print(f"[Error] Model weights not found at {model_path}. Please run train.py first.")
        return

    print(f"Loading model from: {model_path}...")
    model = tf.keras.models.load_model(str(model_path))

    # 1. Standard Test Dataset Evaluation
    print("\n[1/2] Evaluating on Standard Benchmark Test Dataset (dataset/test/)...")
    _, _, test_ds, class_names = load_datasets()
    y_true_std, y_pred_std, y_probs_std, times_std, samples_std = run_dataset_inference(model, test_ds)
    std_metrics = compute_metrics(y_true_std, y_pred_std, y_probs_std, times_std, class_names, "Standard Benchmark Test Set")
    
    # Save standard confusion matrix plot
    cm_std = confusion_matrix(y_true_std, y_pred_std)
    plot_confusion_matrix(cm_std, class_names, "Standard Test Set Confusion Matrix", MODEL_DIR / "standard_test_confusion_matrix.png")

    # 2. Dedicated Real-World Community Test Set Evaluation
    print("\n[2/2] Evaluating on Dedicated Community Test Dataset (dataset/community_test/)...")
    comm_ds, _ = load_community_test_dataset()
    y_true_comm, y_pred_comm, y_probs_comm, times_comm, samples_comm = run_dataset_inference(model, comm_ds)
    comm_metrics = compute_metrics(y_true_comm, y_pred_comm, y_probs_comm, times_comm, class_names, "Community Real-World Test Set")
    
    cm_comm = confusion_matrix(y_true_comm, y_pred_comm)
    plot_confusion_matrix(cm_comm, class_names, "Community Test Set Confusion Matrix", MODEL_DIR / "community_test_confusion_matrix.png")

    # Save metrics JSON files
    std_metrics["timestamp"] = time.strftime("%Y-%m-%d %H:%M:%S")
    std_metrics["model_architecture"] = "EfficientNetV2B0"
    std_metrics["model_file"] = model_path.name
    with open(MODEL_DIR / "evaluation_metrics.json", "w") as f:
        json.dump(std_metrics, f, indent=2)

    comm_metrics["timestamp"] = time.strftime("%Y-%m-%d %H:%M:%S")
    comm_metrics["model_architecture"] = "EfficientNetV2B0"
    with open(MODEL_DIR / "community_test_metrics.json", "w") as f:
        json.dump(comm_metrics, f, indent=2)

    # 3. Print Results Summary
    print("\n" + "=" * 70)
    print("                      EVALUATION RESULTS SUMMARY")
    print("=" * 70)
    print(f"{'Metric':<28} | {'Standard Test Set':<18} | {'Community Test Set':<18}")
    print("-" * 70)
    print(f"{'Total Samples':<28} | {std_metrics['total_samples']:<18} | {comm_metrics['total_samples']:<18}")
    print(f"{'Empirical Accuracy':<28} | {std_metrics['accuracy']}%{'':<11} | {comm_metrics['accuracy']}%{'':<11}")
    print(f"{'Precision (AI Class)':<28} | {std_metrics['precision']}%{'':<11} | {comm_metrics['precision']}%{'':<11}")
    print(f"{'Recall (AI Class)':<28} | {std_metrics['recall']}%{'':<11} | {comm_metrics['recall']}%{'':<11}")
    print(f"{'F1-Score':<28} | {std_metrics['f1_score']}%{'':<11} | {comm_metrics['f1_score']}%{'':<11}")
    print(f"{'Specificity (Real Class)':<28} | {std_metrics['specificity']}%{'':<11} | {comm_metrics['specificity']}%{'':<11}")
    print(f"{'False Positive Rate (FPR)':<28} | {std_metrics['false_positive_rate']}%{'':<11} | {comm_metrics['false_positive_rate']}%{'':<11}")
    print(f"{'False Negative Rate (FNR)':<28} | {std_metrics['false_negative_rate']}%{'':<11} | {comm_metrics['false_negative_rate']}%{'':<11}")
    print(f"{'Avg Latency / Sample':<28} | {std_metrics['avg_inference_latency_ms']} ms{'':<9} | {comm_metrics['avg_inference_latency_ms']} ms{'':<9}")
    print("=" * 70)

    # 4. Print Sample Predictions Table
    print("\n--- Example Test Predictions (Community Set) ---")
    print(f"{'#':<3} | {'Ground Truth':<15} | {'Predicted Label':<16} | {'AI Probability':<15} | {'Verdict':<10}")
    print("-" * 65)
    for i, s in enumerate(samples_comm[:8]):
        gt = class_names[s['true_label']]
        pred = class_names[s['pred_label']]
        prob = f"{s['pred_prob'] * 100:.1f}%"
        verdict = "CORRECT" if s['true_label'] == s['pred_label'] else "INCORRECT"
        print(f"{i+1:<3} | {gt:<15} | {pred:<16} | {prob:<15} | {verdict:<10}")
    print("-" * 65 + "\n")

    return std_metrics, comm_metrics

if __name__ == "__main__":
    evaluate_all()

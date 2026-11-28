"""
Training Convergence and Validation Metrics Inspector
Visualizes epoch-by-epoch loss reduction, accuracy progression, and confusion matrices.
"""

import os
import sys
import json

REPORT_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "cnn_engine", "training_metrics_report.json"))

def draw_ascii_bar(val, max_val=100.0, length=24, char="█"):
    filled = int(round((val / max_val) * length))
    filled = max(0, min(length, filled))
    return char * filled + "░" * (length - filled)

def inspect_convergence():
    if not os.path.exists(REPORT_PATH):
        print(f"[-] No metrics report found at {REPORT_PATH}. Run training first.")
        return

    with open(REPORT_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    print("=" * 80)
    print(" AI CUBES — MODEL TRAINING CONVERGENCE & CLINICAL ACCURACY REPORT")
    print(" Pure Vanilla Backpropagation Engine (Zero External ML Frameworks)")
    print("=" * 80)

    for item in data:
        mid = item.get("model_id", "UNKNOWN")
        name = item.get("pathology_name", "UNKNOWN")
        epochs = item.get("epochs_trained", len(item.get("loss_history", [])))
        f_loss = item.get("final_train_loss", 0.0)
        v_loss = item.get("final_val_loss", 0.0)
        f_acc = item.get("final_train_accuracy", 0.0)
        v_acc = item.get("final_validation_accuracy", 0.0)
        duration = item.get("total_training_duration_sec", 0.0)
        cm = item.get("confusion_matrix", {})
        res = item.get("input_resolution", "128x128")
        best_ep = item.get("best_epoch")

        print(f"\n[MODEL] {mid}: {name}")
        print(f"  Resolution: {res} | Epochs: {epochs} | Training Duration: {duration}s")
        if best_ep:
            print(f"  Optimal Checkpoint Restored: Epoch {best_ep} (Val Loss: {v_loss:.4f})")
        print(f"  Final Train Loss: {f_loss:.4f} | Validation Loss: {v_loss:.4f}")
        print(f"  Train Acc: {f_acc:.1f}% [{draw_ascii_bar(f_acc)}] | Val Acc: {v_acc:.1f}% [{draw_ascii_bar(v_acc)}]")
        print(f"  Confusion Matrix: TP={cm.get('tp',0)}  FP={cm.get('fp',0)}  TN={cm.get('tn',0)}  FN={cm.get('fn',0)}")

        # Print loss progression
        losses = item.get("loss_history", [])
        if losses:
            print("  Loss Progression (per epoch):")
            step = max(1, len(losses) // 6)
            sampled = [(idx + 1, losses[idx]) for idx in range(0, len(losses), step)]
            if (len(losses), losses[-1]) not in sampled:
                sampled.append((len(losses), losses[-1]))
            curve_str = " -> ".join([f"E{e}:{l:.3f}" for e, l in sampled])
            print(f"    {curve_str}")

    print("\n" + "=" * 80)

if __name__ == "__main__":
    inspect_convergence()

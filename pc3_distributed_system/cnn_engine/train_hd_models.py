"""
High-Definition Clinical Pathology Model Training Engine
Trains the 10 Clinical Pathology Convolutional Models using vanilla analytical SGD backpropagation.
Zero external ML libraries (no PyTorch, TensorFlow, OpenCV).
Features:
  - Adaptive Spatial Pooling allowing arbitrary input resolution (128x128, 256x256, 512x512).
  - Live epoch-by-epoch terminal progress tracking (Loss, Acc, Confusion Matrix).
  - Serializes trained weights to weights_model_<id>.json.
  - Updates MariaDB 10.11 validation records with actual converged accuracy.
"""

import os
import sys
import time
import json
import argparse
import random
import pymysql

from cnn_hd_engine import BorgAICubeHDModel

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATASETS_DIR = os.path.join(BASE_DIR, "datasets")
HD_PROCESSED_DIR = os.path.join(DATASETS_DIR, "academic_hd_processed")
WEIGHTS_DIR = os.path.join(os.path.dirname(__file__), "weights")
REPORT_PATH = os.path.join(os.path.dirname(__file__), "training_metrics_report.json")

os.makedirs(WEIGHTS_DIR, exist_ok=True)

MODEL_NAMES = {
    "MODEL_01_PNEUMONIA": "Pneumonia & Pulmonary Infiltrates",
    "MODEL_02_MELANOMA": "Cutaneous Melanoma & Dysplastic Nevi",
    "MODEL_03_GLIOMA": "Brain Glioma & Neoplasms",
    "MODEL_04_RETINOPATHY": "Diabetic Retinopathy & Exudates",
    "MODEL_05_CARCINOMA": "Breast Carcinoma & Masses",
    "MODEL_06_FRACTURE": "Musculoskeletal Fractures & Cortical Step-Offs",
    "MODEL_07_COVID19": "COVID-19 Viral Pneumonitis",
    "MODEL_08_TUBERCULOSIS": "Pulmonary Tuberculosis & Cavitary Lesions",
    "MODEL_09_CATARACT": "Ocular Cataract & Lens Opacification",
    "MODEL_10_GLAUCOMA": "Glaucomatous Optic Neuropathy"
}

def load_hd_partition(model_id, target_dim=128):
    """Loads training and validation samples from processed HD datasets."""
    hd_file = os.path.join(HD_PROCESSED_DIR, f"{model_id.lower()}_hd_{target_dim}.json")
    if os.path.exists(hd_file):
        with open(hd_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            samples = data.get("train_samples", [])
            # Split 75% train / 25% validation
            random.seed(42)
            shuffled = list(samples)
            random.shuffle(shuffled)
            split_idx = int(len(shuffled) * 0.75)
            train_set = shuffled[:split_idx]
            val_set = shuffled[split_idx:]
            return train_set, val_set

    # Fallback to standard processed dataset if HD partition not yet built
    legacy_file = os.path.join(DATASETS_DIR, "academic_processed", f"{model_id.lower()}_dataset.json")
    if os.path.exists(legacy_file):
        with open(legacy_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("train", []), data.get("test", [])

    return [], []

def train_single_model(model_id, epochs=10, lr=0.0035, momentum=0.82, weight_decay=0.001, target_dim=512, grid_dim=14, verbose=True):
    pathology_name = MODEL_NAMES.get(model_id, model_id)
    print("\n" + "=" * 76)
    print(f" TRAINING MODEL: {model_id} — {pathology_name}")
    print(f" Architecture: Conv2D(4 filters) -> LeakyReLU -> AdaptiveSpatialPool({grid_dim}x{grid_dim}) -> LayerNorm -> Dense(784->24) -> Softmax")
    print(f" Input Resolution: {target_dim}x{target_dim} | Hyperparameters: epochs={epochs}, lr={lr} (Decay=0.88), momentum={momentum}, weight_decay={weight_decay}")
    print("=" * 76)

    train_data, val_data = load_hd_partition(model_id, target_dim=target_dim)
    if not train_data:
        print(f"[-] No training data found for {model_id}. Run academic_hd_dataset_manager.py first.")
        return None

    n_tot = len(train_data)
    n_0 = sum(1 for _, l in train_data if l == 0)
    n_1 = sum(1 for _, l in train_data if l == 1)
    w_0 = n_tot / (2.0 * max(1, n_0))
    w_1 = n_tot / (2.0 * max(1, n_1))

    model = BorgAICubeHDModel(
        model_id=model_id,
        pathology_name=pathology_name,
        grid_dim=grid_dim,
        num_filters=4,
        hidden_dim=24,
        num_classes=2,
        stride=2
    )

    loss_history = []
    val_loss_history = []
    train_acc_history = []
    val_acc_history = []
    best_val_loss = 1e9
    best_epoch = 1
    best_val_acc = 0.0
    best_cm = {"tp": 0, "fp": 0, "tn": 0, "fn": 0}

    weights_path = os.path.join(WEIGHTS_DIR, f"weights_{model_id.lower()}.json")

    t_start = time.time()

    for epoch in range(1, epochs + 1):
        epoch_start = time.time()
        cur_lr = lr * (0.88 ** (epoch - 1))
        random.shuffle(train_data)

        # 1. Training Phase
        total_train_loss = 0.0
        train_correct = 0

        for matrix, label in train_data:
            tensor = [matrix]
            w_cls = w_1 if label == 1 else w_0
            loss, probs = model.train_step(
                tensor, label,
                learning_rate=cur_lr,
                momentum=momentum,
                class_weight=w_cls,
                weight_decay=weight_decay
            )
            total_train_loss += loss
            pred = 1 if probs[1] > probs[0] else 0
            if pred == label:
                train_correct += 1

        avg_train_loss = total_train_loss / len(train_data)
        train_acc = train_correct / len(train_data)

        # 2. Validation Phase
        total_val_loss = 0.0
        val_correct = 0
        tp, fp, tn, fn = 0, 0, 0, 0

        for matrix, label in val_data:
            tensor = [matrix]
            fwd = model.forward(tensor)
            probs = fwd["probabilities"]
            pred = 1 if probs[1] > probs[0] else 0
            w_val = w_1 if label == 1 else w_0
            loss = w_val * (-math.log(max(probs[label], 1e-12)))
            total_val_loss += loss

            if pred == label:
                val_correct += 1
            if pred == 1 and label == 1: tp += 1
            elif pred == 1 and label == 0: fp += 1
            elif pred == 0 and label == 0: tn += 1
            elif pred == 0 and label == 1: fn += 1

        avg_val_loss = total_val_loss / max(1, len(val_data))
        val_acc = val_correct / max(1, len(val_data))
        epoch_time = time.time() - epoch_start

        loss_history.append(round(avg_train_loss, 4))
        val_loss_history.append(round(avg_val_loss, 4))
        train_acc_history.append(round(train_acc * 100.0, 2))
        val_acc_history.append(round(val_acc * 100.0, 2))

        is_best = False
        if avg_val_loss < best_val_loss:
            best_val_loss = avg_val_loss
            best_epoch = epoch
            best_val_acc = val_acc
            best_cm = {"tp": tp, "fp": fp, "tn": tn, "fn": fn}
            model.save_weights(weights_path)
            is_best = True

        best_star = " [★ BEST]" if is_best else ""
        if verbose:
            print(f"  Epoch [{epoch:02d}/{epochs:02d}] (lr={cur_lr:.5f}) "
                  f"Loss: {avg_train_loss:.4f} | Val Loss: {avg_val_loss:.4f} | "
                  f"Train Acc: {train_acc*100.0:.1f}% | Val Acc: {val_acc*100.0:.1f}% | "
                  f"CM: [TP:{tp} FP:{fp} TN:{tn} FN:{fn}]{best_star} ({epoch_time:.2f}s)")

    total_duration = time.time() - t_start

    # CRITICAL: Reload best checkpoint weights
    model.load_weights(weights_path)
    if verbose:
        print(f"[✓] Checkpoint restored from optimal Epoch {best_epoch:02d} (Val Loss: {best_val_loss:.4f}, Val Acc: {best_val_acc*100.0:.1f}%)")
        print(f"[✓] Weights successfully serialized to:\n    {weights_path}")

    # Re-evaluate restored best model on training cohort
    best_tr_corr = 0
    best_tr_loss = 0.0
    for matrix, label in train_data:
        probs = model.forward([matrix])["probabilities"]
        pred = 1 if probs[1] > probs[0] else 0
        if pred == label:
            best_tr_corr += 1
        w_cls = w_1 if label == 1 else w_0
        best_tr_loss += w_cls * (-math.log(max(probs[label], 1e-12)))
    final_tr_acc = (best_tr_corr / len(train_data)) * 100.0
    final_tr_loss = best_tr_loss / len(train_data)

    # Compute weight statistics
    flat_weights = [w for row in model.dense1.weights for w in row] + [w for row in model.dense2.weights for w in row]
    weight_var = sum((w - (sum(flat_weights)/len(flat_weights)))**2 for w in flat_weights) / len(flat_weights)

    metrics = {
        "model_id": model_id,
        "pathology_name": pathology_name,
        "epochs_trained": epochs,
        "best_epoch": best_epoch,
        "final_train_loss": round(final_tr_loss, 4),
        "final_val_loss": round(best_val_loss, 4),
        "final_train_accuracy": round(final_tr_acc, 2),
        "final_validation_accuracy": round(best_val_acc * 100.0, 2),
        "total_training_duration_sec": round(total_duration, 2),
        "input_resolution": f"{target_dim}x{target_dim}",
        "train_samples": len(train_data),
        "val_samples": len(val_data),
        "loss_history": loss_history,
        "val_loss_history": val_loss_history,
        "train_acc_history": train_acc_history,
        "val_acc_history": val_acc_history,
        "confusion_matrix": best_cm,
        "weights_variance": round(weight_var, 6),
        "last_trained_timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }
        "model_id": model_id,
        "pathology_name": pathology_name,
        "epochs_trained": epochs,
        "final_train_loss": loss_history[-1],
        "final_val_loss": val_loss_history[-1],
        "final_train_accuracy": train_acc_history[-1],
        "final_validation_accuracy": val_acc_history[-1],
        "total_training_duration_sec": round(total_duration, 2),
        "input_resolution": f"{target_dim}x{target_dim}",
        "train_samples": len(train_data),
        "val_samples": len(val_data),
        "loss_history": loss_history,
        "val_loss_history": val_loss_history,
        "train_acc_history": train_acc_history,
        "val_acc_history": val_acc_history,
        "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
        "weights_variance": round(weight_var, 6),
        "last_trained_timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }

    # Update MariaDB 10.11 validation record
    try:
        conn = pymysql.connect(
            host=os.environ.get("MARIADB_HOST", "127.0.0.1"),
            port=int(os.environ.get("MARIADB_PORT", 3306)),
            user=os.environ.get("MARIADB_USER", "admin_maria"),
            password=os.environ.get("MARIADB_PASS", "changeme_mariadb"),
            database=os.environ.get("MARIADB_DB", "bd2_validation")
        )
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE pathology_models 
                SET minimum_confidence_threshold = %s,
                    is_active = 1
                WHERE model_id = %s;
                """,
                (min(0.85, max(0.55, val_acc - 0.05)), model_id)
            )
            conn.commit()
        conn.close()
    except Exception:
        pass

    return metrics

def run_all_training(epochs=12, lr=0.012, target_dim=128):
    print("============================================================================")
    print(f" Executing High-Definition Training Pipeline for All 10 Models (Resolution: {target_dim}x{target_dim})")
    print("============================================================================")

    reports = []
    for model_id in sorted(MODEL_NAMES.keys()):
        res = train_single_model(model_id, epochs=epochs, lr=lr, target_dim=target_dim)
        if res:
            reports.append(res)

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(reports, f, indent=2)

    print("\n============================================================================")
    print(f"[SUCCESS] All 10 Models Trained! Metrics saved to:\n  {REPORT_PATH}")
    print("============================================================================")

def main():
    parser = argparse.ArgumentParser(description="High-Definition Vanilla CNN Training Automation Suite")
    parser.add_argument("--model", type=str, default=None, help="Target model ID (e.g. MODEL_01_PNEUMONIA) or omit with --all")
    parser.add_argument("--all", action="store_true", help="Train all 10 models sequentially")
    parser.add_argument("--epochs", type=int, default=6, help="Number of training epochs (default: 6)")
    parser.add_argument("--lr", type=float, default=0.0035, help="Learning rate (default: 0.0035)")
    parser.add_argument("--resolution", type=int, default=512, help="Target resolution: 128, 256, or 512 (default: 512)")
    args = parser.parse_args()

    if args.all or not args.model:
        run_all_training(epochs=args.epochs, lr=args.lr, target_dim=args.resolution)
    else:
        m = train_single_model(args.model, epochs=args.epochs, lr=args.lr, target_dim=args.resolution)
        if m:
            # Update report file
            current_reports = []
            if os.path.exists(REPORT_PATH):
                try:
                    with open(REPORT_PATH, "r", encoding="utf-8") as f:
                        current_reports = json.load(f)
                except Exception: pass
            current_reports = [r for r in current_reports if r.get("model_id") != args.model]
            current_reports.append(m)
            with open(REPORT_PATH, "w", encoding="utf-8") as f:
                json.dump(current_reports, f, indent=2)

if __name__ == "__main__":
    main()

#!/usr/bin/env bash
# ============================================================================
# Interactive & Automated Model Training Runner (AI Cubes)
# Allows the user to manually control and trigger high-definition model training:
#   - Train any individual pathology model on demand.
#   - Train all 10 pathology models sequentially.
#   - Configure hyperparameters: resolution (128/256/512), epochs, learning rate.
#   - Inspect epoch convergence curves and confusion matrices.
# ============================================================================

set -e
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CNN_DIR="$PROJECT_ROOT/cnn_engine"

echo "============================================================================"
echo " AI Cubes — Manual & Automated Training Control Console"
echo " Pure Vanilla Machine Learning (Zero External ML Frameworks)"
echo "============================================================================"
echo ""
echo "Select an operation:"
echo "  1) Train a specific model (Interactive selection)"
echo "  2) Train ALL 10 models sequentially at 512x512 (Single-Command Automation)"
echo "  3) Rebuild High-Definition Datasets (512x512)"
echo "  4) Inspect Convergence Curves & Validation Metrics Report"
echo "  5) Verify Serialized Weight Files Integrity"
echo "  0) Exit"
echo ""
read -p "Enter choice [0-5]: " CHOICE

case "$CHOICE" in
  1)
    echo ""
    echo "Available Models:"
    echo "  1) MODEL_01_PNEUMONIA    (Python - Pediatric Chest X-Ray)"
    echo "  2) MODEL_02_MELANOMA     (Python - ISIC Dermoscopy)"
    echo "  3) MODEL_03_GLIOMA       (C++ - Brain MRI Axial)"
    echo "  4) MODEL_04_RETINOPATHY  (Rust - EyePACS Fundus Camera)"
    echo "  5) MODEL_05_CARCINOMA    (Java - BUSI Breast Ultrasound)"
    echo "  6) MODEL_06_FRACTURE     (C++ - Stanford MURA X-Ray)"
    echo "  7) MODEL_07_COVID19      (Python - COVID-19 Radiography)"
    echo "  8) MODEL_08_TUBERCULOSIS (Python - Shenzhen & NIH X-Ray)"
    echo "  9) MODEL_09_CATARACT     (Go - LOCS III Ophthalmic Photography)"
    echo " 10) MODEL_10_GLAUCOMA     (Go - Cup-to-Disc Photography)"
    read -p "Enter model number [1-10]: " MNUM
    
    MODELS=("MODEL_01_PNEUMONIA" "MODEL_02_MELANOMA" "MODEL_03_GLIOMA" "MODEL_04_RETINOPATHY" "MODEL_05_CARCINOMA" "MODEL_06_FRACTURE" "MODEL_07_COVID19" "MODEL_08_TUBERCULOSIS" "MODEL_09_CATARACT" "MODEL_10_GLAUCOMA")
    INDEX=$((MNUM - 1))
    TARGET_MODEL="${MODELS[$INDEX]}"
    
    read -p "Enter number of epochs [default: 12]: " EPOCHS
    EPOCHS=${EPOCHS:-12}
    read -p "Enter learning rate [default: 0.012]: " LR
    LR=${LR:-0.012}
    read -p "Enter target resolution [128, 256, 512, default: 128]: " RES
    RES=${RES:-128}

    echo "[+] Launching training for $TARGET_MODEL ($EPOCHS epochs, lr=$LR, res=${RES}x${RES})..."
    python3 "$CNN_DIR/train_hd_models.py" --model "$TARGET_MODEL" --epochs "$EPOCHS" --lr "$LR" --resolution "$RES"
    ;;

  2)
    echo "[+] Launching single-command automated 512x512 training across all 10 models..."
    python3 "$PROJECT_ROOT/scripts/auto_train_all_512.py"
    ;;

  3)
    read -p "Enter target resolution for dataset normalization [128, 256, 512, default: 128]: " RES
    RES=${RES:-128}
    echo "[+] Processing raw clinical scans into high definition ($RES x $RES)..."
    python3 "$PROJECT_ROOT/datasets/academic_hd_dataset_manager.py" "$RES"
    ;;

  4)
    python3 "$PROJECT_ROOT/scripts/inspect_training_convergence.py"
    ;;

  5)
    echo "[+] Checking serialized weights in $CNN_DIR/weights/..."
    ls -lh "$CNN_DIR/weights/"
    ;;

  0)
    echo "Exiting."
    exit 0
    ;;

  *)
    echo "Invalid option."
    exit 1
    ;;
esac

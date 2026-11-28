#!/usr/bin/env bash
# ============================================================================
# Single-Command Automation: Train All 10 Models at 512x512 High Definition
# ============================================================================

set -e
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "============================================================================"
echo " Executing Full 512x512 Automated Training Pipeline (AI Cubes)"
echo " Operating strictly on High Definition (512x512) Clinical Matrices"
echo "============================================================================"

python3 "$PROJECT_ROOT/scripts/auto_train_all_512.py"

echo ""
echo "[✓] Automated 512x512 training complete. Weights updated in cnn_engine/weights/."
echo "[✓] To activate cluster with new weights, run: python3 scripts/launch_distributed_cluster.py"

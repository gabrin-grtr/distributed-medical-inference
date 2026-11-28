#!/usr/bin/env bash
# ==============================================================================
# AI Cubes — Master Deployment and Orchestration Pipeline (PC3 CC4P1)
# Verifies databases, compiles 5 heterogeneous languages, starts multi-cube pool,
# activates intelligent Load Balancer, and serves Web + TCP Sockets.
# ==============================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

echo "============================================================================"
echo " DEPLOYING AI CUBES DISTRIBUTED SYSTEM"
echo " Target: Heterogeneous 5-Language Medical Diagnostic Architecture"
echo " Root:   ${ROOT_DIR}"
echo "============================================================================"

# 1. Verify Databases and Messaging Broker
echo "[1/5] Checking Infrastructure Ecosystem..."
python3 "${ROOT_DIR}/infrastructure/verify_infrastructure.py"

# 2. Build Native AI Worker Cubes (C++, Go, Java, Rust)
echo "[2/5] Compiling Heterogeneous AI Cubes..."
echo "  [*] Compiling C++17 OpenMP AI Cube..."
(cd "${ROOT_DIR}/workers/worker_ia_cube_cpp" && g++ -O3 -fopenmp cpp_worker_cube.cpp -o cpp_worker_cube)

echo "  [*] Compiling Go Goroutines AI Cube..."
(cd "${ROOT_DIR}/workers/worker_ia_cube_go" && go build -o go_worker_cube go_worker_cube.go)

echo "  [*] Compiling Java 25 Virtual Threads AI Cube..."
(cd "${ROOT_DIR}/workers/worker_ia_cube_java" && javac -d . JavaWorkerCube.java)

echo "  [*] Compiling Rust 2021 Safe Concurrency AI Cube..."
(cd "${ROOT_DIR}/workers/worker_ia_cube_rust" && cargo build --release -q)

echo "  [*] Compiling Desktop Clinical Java App..."
(cd "${ROOT_DIR}/clients/client_desktop_java" && javac -d . DesktopDiagnosticApp.java)

echo "[✓] All native worker cubes successfully compiled!"

# 3. Verify Android APK Deliverable
echo "[3/5] Verifying Android Mobile Deliverable..."
APK_PATH="${ROOT_DIR}/dist/android/AICubes_Clinical_Client.apk"
if [ -f "${APK_PATH}" ]; then
    echo "  [✓] Android APK verified: $(ls -lh "${APK_PATH}" | awk '{print $9, "(" $5 ")"}')"
else
    echo "  [!] APK missing in dist. Copying..."
    mkdir -p "${ROOT_DIR}/dist/android"
    cp "${ROOT_DIR}/clients/client_android/AICubes_Clinical_Client.apk" "${APK_PATH}"
fi

# 4. Verify Weights for All 10 Models
echo "[4/5] Checking Serialized HD 512x512 Model Weights..."
python3 -c "
import os, sys
weights_dir = '${ROOT_DIR}/cnn_engine/weights'
models = [
    'model_01_pneumonia', 'model_02_melanoma', 'model_03_glioma', 'model_04_retinopathy',
    'model_05_carcinoma', 'model_06_fracture', 'model_07_covid19', 'model_08_tuberculosis',
    'model_09_cataract', 'model_10_glaucoma'
]
missing = [m for m in models if not os.path.exists(os.path.join(weights_dir, f'weights_{m}.json'))]
if missing:
    print('  [!] Some weights are missing:', missing)
    sys.exit(1)
else:
    print('  [✓] All 10 pathology weights verified in cnn_engine/weights/')
"

# 5. Launch Cluster Orchestrator with Load Balancer
echo "[5/5] Launching Distributed Multi-Cube Cluster..."
echo "============================================================================"
echo " ACCESS POINTS:"
echo "   - Web Clinical Workstation:   http://localhost:8080/"
echo "   - Verification & Inspector:   http://localhost:8080/inspector"
echo "   - Load Balancer API:          http://localhost:8080/api/load-balancer/status"
echo "   - Raw TCP Sockets Gateway:    127.0.0.1:9000 (PC & Android Clients)"
echo "   - Desktop PC Client Launcher: python3 pc3_distributed_system/clients/client_desktop_python/desktop_clinical_workstation.py"
echo "   - Android APK:                pc3_distributed_system/dist/android/AICubes_Clinical_Client.apk"
echo "============================================================================"

exec python3 "${ROOT_DIR}/scripts/launch_distributed_cluster.py"

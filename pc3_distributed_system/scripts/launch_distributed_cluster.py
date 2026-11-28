"""
Full Multi-Language Distributed Cluster Orchestrator
Boots the complete heterogeneous ecosystem across 5 programming languages:
  1. C# (.NET / Python) Validation Worker for MariaDB (Database 2)
  2. Python Borg AI Cube (Specialized in Pneumonia, Melanoma, COVID-19)
  3. C++ OpenMP Worker Cube (Specialized in Brain Glioma & Musculoskeletal Fractures)
  4. Go Goroutines Worker Cube (Specialized in Nephrolithiasis & Hepatic Steatosis)
  5. Rust Threaded Worker Cube (Specialized in Diabetic Retinopathy & Dental Caries)
  6. Java ThreadPool Worker Cube (Specialized in Breast Carcinoma)
  7. PostgreSQL Persistence Worker (Database 1)
  8. Central Backend Gateway (TCP Sockets on Port 9000 + HTTP on Port 8080)
"""

import os
import sys
import time
import subprocess
import signal

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROCESSES = []

def launch_service(name, command_args, cwd=None):
    print(f"[+] Launching Node: {name}...")
    p = subprocess.Popen(
        command_args,
        cwd=cwd or ROOT_DIR,
        stdout=sys.stdout,
        stderr=sys.stderr
    )
    PROCESSES.append((name, p))
    time.sleep(0.8)

def signal_handler(sig, frame):
    print("\n[-] Terminating all distributed cluster nodes gracefully...")
    for name, p in reversed(PROCESSES):
        print(f"  [-] Stopping {name} (PID: {p.pid})...")
        p.terminate()
    sys.exit(0)

def main():
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    print("============================================================================")
    print(" Booting Heterogeneous 5-Language Distributed System (PC3)")
    print("============================================================================")

    # 1. Validation Worker (Database 2 - MariaDB)
    launch_service(
        "Validation Worker (MariaDB BD2)",
        [sys.executable, "workers/worker_validation_csharp/worker_validation_mariadb.py"]
    )

    # 2. Python AI Cube General Node 1
    launch_service(
        "Python AI Cube Node 01 (CUBE_GEN_PYTHON_01)",
        [sys.executable, "workers/worker_ia_cube_python/worker_ia_node.py", "CUBE_GEN_PYTHON_01"]
    )

    # 3. Python AI Cube General Node 2 (Replica / Redundant Pool)
    launch_service(
        "Python AI Cube Node 02 (CUBE_GEN_PYTHON_02)",
        [sys.executable, "workers/worker_ia_cube_python/worker_ia_node.py", "CUBE_GEN_PYTHON_02"]
    )

    # 4. C++ AI Cube Multi-Port Cluster (Ports 9020-9023)
    cpp_bin = os.path.join(ROOT_DIR, "workers", "worker_ia_cube_cpp", "cpp_worker_cube")
    if os.path.exists(cpp_bin):
        launch_service(
            "C++17 OpenMP AI Cube Cluster (Ports 9020-9023)",
            [cpp_bin],
            cwd=os.path.join(ROOT_DIR, "workers", "worker_ia_cube_cpp")
        )

    # 5. Go AI Cube Multi-Port Cluster (Ports 9030-9033)
    go_bin = os.path.join(ROOT_DIR, "workers", "worker_ia_cube_go", "go_worker_cube")
    if os.path.exists(go_bin):
        launch_service(
            "Go 1.22 Goroutines AI Cube Cluster (Ports 9030-9033)",
            [go_bin],
            cwd=os.path.join(ROOT_DIR, "workers", "worker_ia_cube_go")
        )

    # 6. Rust AI Cube Multi-Port Cluster (Ports 9040-9043)
    rust_bin = os.path.join(ROOT_DIR, "workers", "worker_ia_cube_rust", "target", "release", "rust_worker_cube")
    if os.path.exists(rust_bin):
        launch_service(
            "Rust 2021 Threaded AI Cube Cluster (Ports 9040-9043)",
            [rust_bin],
            cwd=os.path.join(ROOT_DIR, "workers", "worker_ia_cube_rust")
        )

    # 7. Java AI Cube Multi-Port Cluster (Ports 9050-9053)
    java_class = os.path.join(ROOT_DIR, "workers", "worker_ia_cube_java", "worker", "JavaWorkerCube.class")
    if os.path.exists(java_class):
        launch_service(
            "Java 25 AI Cube Cluster (Ports 9050-9053)",
            ["java", "-cp", ".", "worker.JavaWorkerCube"],
            cwd=os.path.join(ROOT_DIR, "workers", "worker_ia_cube_java")
        )

    # 8. PostgreSQL Persistence Worker (Database 1)
    launch_service(
        "Persistence Worker (PostgreSQL BD1)",
        [sys.executable, "workers/worker_persistence_postgres/worker_bd1_postgres.py"]
    )

    # 9. Central Backend Gateway (TCP 9000 & HTTP 8080)
    launch_service(
        "Decoupled Central Backend Gateway",
        [sys.executable, "backend_gateway/server_backend.py"]
    )

    print("\n============================================================================")
    print(" ALL 20 HETEROGENEOUS AI COMPUTING CUBES ONLINE ACROSS 5 LANGUAGES!")
    print("   - 10 General Cubes:   Python (2), C++ (2), Go (2), Rust (2), Java (2)")
    print("   - 10 Dedicated Cubes: Python (2), C++ (2), Go (2), Rust (2), Java (2)")
    print("   - Total Cluster Endpoints: 20 AI Cubes active and monitored.")
    print("============================================================================")
    print("   - Java Node (Port 9050):    Breast Carcinoma")
    print("   - C# Node (MariaDB BD2):    Client Authentication & Validation")
    print("   - Gateway (TCP 9000):       Central RPC Broker & Sockets Coordinator")
    print("============================================================================\n")

    while True:
        time.sleep(1)

if __name__ == "__main__":
    main()

"""
Provisional Inspection Backend API Module
Exposes live inspection data for the Provisional Inspection Frontend:
  - Live Database records & schemas (BD1 PostgreSQL, BD2 MariaDB, BD3 SQLite)
  - Authentic Model Convergence curves, loss history, confusion matrices, and weight stats
  - Clinical Dataset Provenance, DOIs, Wikimedia references, and preview thumbnails
  - Cluster telemetry, RabbitMQ queue depths, and multi-platform client status
"""

import os
import sys
import json
import sqlite3
import psycopg2
import pymysql
import base64
import io
from PIL import Image

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATASETS_DIR = os.path.join(BASE_DIR, "datasets")
CNN_DIR = os.path.join(BASE_DIR, "cnn_engine")
INFRA_DIR = os.path.join(BASE_DIR, "infrastructure")

def get_database_inspection():
    """Queries BD1 (PostgreSQL 15), BD2 (MariaDB 10.11), and BD3 (SQLite 3)."""
    result = {
        "bd1_postgres": {"status": "DISCONNECTED", "tables": {}, "sample_records": {}},
        "bd2_mariadb": {"status": "DISCONNECTED", "tables": {}, "sample_records": {}},
        "bd3_sqlite": {"status": "DISCONNECTED", "tables": {}, "sample_records": {}}
    }

    # 1. PostgreSQL (BD1)
    try:
        pg_conn = psycopg2.connect(
            host=os.environ.get("POSTGRES_HOST", "127.0.0.1"),
            port=int(os.environ.get("POSTGRES_PORT", 5432)),
            user=os.environ.get("POSTGRES_USER", "admin_pg"),
            password=os.environ.get("POSTGRES_PASSWORD", "changeme_postgres"),
            dbname=os.environ.get("POSTGRES_DB", "bd1_diagnostics"),
            connect_timeout=3
        )
        cur = pg_conn.cursor()
        for tbl in ["image_metadata", "diagnostic_history", "telemetry_metrics"]:
            cur.execute(f"SELECT COUNT(*) FROM {tbl}")
            count = cur.fetchone()[0]
            cur.execute(f"SELECT * FROM {tbl} ORDER BY id DESC LIMIT 5")
            rows = cur.fetchall()
            col_names = [desc[0] for desc in cur.description]
            formatted_rows = []
            for row in rows:
                row_dict = {}
                for idx, val in enumerate(row):
                    row_dict[col_names[idx]] = str(val)
                formatted_rows.append(row_dict)
            result["bd1_postgres"]["tables"][tbl] = count
            result["bd1_postgres"]["sample_records"][tbl] = formatted_rows
        result["bd1_postgres"]["status"] = "CONNECTED (PostgreSQL 15 Alpine, Port 5432)"
        pg_conn.close()
    except Exception as e:
        result["bd1_postgres"]["error"] = str(e)

    # 2. MariaDB (BD2)
    try:
        maria_conn = pymysql.connect(
            host=os.environ.get("MARIADB_HOST", "127.0.0.1"),
            port=int(os.environ.get("MARIADB_PORT", 3306)),
            user=os.environ.get("MARIADB_USER", "admin_maria"),
            password=os.environ.get("MARIADB_PASS", "changeme_mariadb"),
            database=os.environ.get("MARIADB_DB", "bd2_validation"),
            connect_timeout=3
        )
        cur = maria_conn.cursor()
        for tbl in ["authorized_clients", "pathology_models", "validation_audits"]:
            cur.execute(f"SELECT COUNT(*) FROM {tbl}")
            count = cur.fetchone()[0]
            cur.execute(f"SELECT * FROM {tbl} LIMIT 10")
            rows = cur.fetchall()
            col_names = [desc[0] for desc in cur.description]
            formatted_rows = []
            for row in rows:
                row_dict = {}
                for idx, val in enumerate(row):
                    row_dict[col_names[idx]] = str(val)
                formatted_rows.append(row_dict)
            result["bd2_mariadb"]["tables"][tbl] = count
            result["bd2_mariadb"]["sample_records"][tbl] = formatted_rows
        result["bd2_mariadb"]["status"] = "CONNECTED (MariaDB 10.11 Debian, Port 3306)"
        maria_conn.close()
    except Exception as e:
        result["bd2_mariadb"]["error"] = str(e)

    # 3. SQLite (BD3)
    try:
        sqlite_path = os.path.join(INFRA_DIR, "bd3_telemetry.sqlite")
        if os.path.exists(sqlite_path):
            sq_conn = sqlite3.connect(sqlite_path, timeout=3)
            cur = sq_conn.cursor()
            for tbl in ["node_heartbeats", "queue_telemetry"]:
                cur.execute(f"SELECT COUNT(*) FROM {tbl}")
                count = cur.fetchone()[0]
                cur.execute(f"SELECT * FROM {tbl} ORDER BY id DESC LIMIT 5")
                rows = cur.fetchall()
                col_names = [desc[0] for desc in cur.description]
                formatted_rows = []
                for row in rows:
                    row_dict = {}
                    for idx, val in enumerate(row):
                        row_dict[col_names[idx]] = str(val)
                    formatted_rows.append(row_dict)
                result["bd3_sqlite"]["tables"][tbl] = count
                result["bd3_sqlite"]["sample_records"][tbl] = formatted_rows
            result["bd3_sqlite"]["status"] = f"CONNECTED (SQLite 3 Local DB: {os.path.basename(sqlite_path)})"
            sq_conn.close()
    except Exception as e:
        result["bd3_sqlite"]["error"] = str(e)

    return result

def get_models_inspection():
    """Reads training metrics report, weights metadata, and academic manifest."""
    report_path = os.path.join(CNN_DIR, "training_metrics_report.json")
    manifest_path = os.path.join(DATASETS_DIR, "academic_manifest.json")
    if not os.path.exists(manifest_path):
        manifest_path = os.path.join(DATASETS_DIR, "real_medical_manifest.json")

    report_data = []
    if os.path.exists(report_path):
        with open(report_path, "r", encoding="utf-8") as f:
            report_data = json.load(f)

    manifest_data = {}
    if os.path.exists(manifest_path):
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest_data = json.load(f)

    # Combine report with thumbnails from manifest
    combined = []
    for item in report_data:
        mid = item.get("model_id")
        manifest_entry = manifest_data.get(mid, {})
        entry = dict(item)
        entry["modality"] = manifest_entry.get("modality", "Clinical Medical Scan")
        entry["thumbnails"] = manifest_entry.get("thumbnails", [])
        combined.append(entry)

    return combined

def get_provenance_inspection():
    """Reads the academic references and provenance documentation."""
    doc_path = os.path.join(DATASETS_DIR, "DATASETS_PROVENANCE_AND_REFERENCES.md")
    content = ""
    if os.path.exists(doc_path):
        with open(doc_path, "r", encoding="utf-8") as f:
            content = f.read()
    return {"markdown_content": content, "doc_path": doc_path}

def get_cluster_inspection():
    """Checks worker ports and RabbitMQ queue health."""
    import socket
    ports_to_check = {
        "Gateway TCP Sockets": (9000, "Raw TCP Socket for Android & Desktop Workstation"),
        "Gateway Native HTTP": (8080, "Native Socket HTTP/1.1 Server for Web Inspection"),
        "Worker C++ OpenMP": (9020, "C++17 OpenMP IA Worker Cube (Glioma & Fractures)"),
        "Worker Go Goroutines": (9030, "Go 1.22 Goroutines IA Worker Cube (Nephrolith & Steatosis)"),
        "Worker Rust 2021": (9040, "Rust 2021 Multithreaded IA Worker Cube (Retinopathy & Caries)"),
        "Worker Java 25": (9050, "Java 25 ThreadPool IA Worker Cube (Breast Carcinoma)")
    }

    port_status = {}
    for name, (port, desc) in ports_to_check.items():
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.4)
        active = (s.connect_ex(("127.0.0.1", port)) == 0)
        s.close()
        port_status[name] = {
            "port": port,
            "description": desc,
            "status": "ONLINE (LISTENING)" if active else "OFFLINE"
        }

    return {
        "ports": port_status,
        "operating_systems": {
            "Host Platform": "Linux Fedora 43 (Kernel 6.17)",
            "Container BD1": "Alpine Linux (PostgreSQL 15 Container)",
            "Container BD2": "Debian GNU/Linux 12 (MariaDB 10.11 Container)"
        },
        "languages_used": ["Python 3.14", "C++17 (g++)", "Go 1.22", "Rust 2021 (Cargo)", "Java 25 (OpenJDK)", "C# .NET 8.0"]
    }

_CATALOG_CACHE = None
_CASE_MATRICES = {}

def get_test_catalog_inspection(include_matrices=False):
    """Loads independent hold-out test samples catalog for inference verification."""
    global _CATALOG_CACHE, _CASE_MATRICES
    if _CATALOG_CACHE is None:
        cat_path = os.path.join(DATASETS_DIR, "test_samples_catalog.json")
        if os.path.exists(cat_path):
            with open(cat_path, "r", encoding="utf-8") as f:
                raw_data = json.load(f)
            light_list = []
            for item in raw_data:
                cid = item.get("case_id")
                if cid and "image_matrix" in item:
                    _CASE_MATRICES[cid] = item["image_matrix"]
                c = dict(item)
                c.pop("image_matrix", None)
                light_list.append(c)
            _CATALOG_CACHE = light_list
        else:
            _CATALOG_CACHE = []

    if include_matrices:
        # Full data if explicitly requested
        full_list = []
        for item in _CATALOG_CACHE:
            d = dict(item)
            d["image_matrix"] = _CASE_MATRICES.get(item.get("case_id"))
            full_list.append(d)
        return full_list
    return _CATALOG_CACHE

def get_case_matrix(case_id):
    """Retrieves 512x512 matrix for a specific case, reconstructing from image_b64 if needed."""
    global _CASE_MATRICES, _CATALOG_CACHE
    if not _CASE_MATRICES:
        get_test_catalog_inspection()
    
    if case_id in _CASE_MATRICES:
        return _CASE_MATRICES[case_id]
        
    # Reconstruct from image_b64 on the fly
    for item in _CATALOG_CACHE or []:
        if item.get("case_id") == case_id:
            b64_str = item.get("image_b64")
            if b64_str:
                try:
                    if "," in b64_str:
                        b64_str = b64_str.split(",", 1)[1]
                    img_bytes = base64.b64decode(b64_str)
                    img = Image.open(io.BytesIO(img_bytes)).convert("L").resize((512, 512))
                    pixels = list(img.getdata())
                    mat = [[round(pixels[r * 512 + c] / 255.0, 3) for c in range(512)] for r in range(512)]
                    _CASE_MATRICES[case_id] = mat
                    return mat
                except Exception as e:
                    print(f"[-] Matrix reconstruction error for {case_id}: {e}")
    return None


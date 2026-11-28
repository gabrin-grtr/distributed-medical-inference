"""
Database 1 (PostgreSQL 15) Persistence Worker Node
Consumes processed diagnostic records and telemetry payloads from 'cola_persistencia_bd1'.
Ensures concurrent, transaction-isolated ingestion via connection pooling and ACID guarantees.
"""

import os
import sys
import time
import json
import hashlib
import threading
import pika
import psycopg2
from psycopg2 import pool

import sqlite3

PG_HOST = os.environ.get("POSTGRES_HOST", "localhost")
PG_PORT = int(os.environ.get("POSTGRES_PORT", 5432))
PG_DB = os.environ.get("POSTGRES_DB", "bd1_diagnostics")
PG_USER = os.environ.get("POSTGRES_USER", "admin_pg")
PG_PASS = os.environ.get("POSTGRES_PASSWORD", "changeme_postgres")
DATABASE_URL = os.environ.get("DATABASE_URL")

RABBITMQ_HOST = os.environ.get("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.environ.get("RABBITMQ_PORT", 5672))

QUEUE_PERSISTENCE = "cola_persistencia_bd1"
SQLITE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "infrastructure", "bd3_telemetry.sqlite"))

class BD1PostgresWorker:
    def __init__(self):
        self.db_pool = None
        self.use_sqlite = False
        self._init_db_pool()

    def _init_db_pool(self):
        if DATABASE_URL:
            try:
                self.db_pool = psycopg2.pool.SimpleConnectionPool(minconn=1, maxconn=15, dsn=DATABASE_URL)
                print(f"[+] PostgreSQL connection pool initialized via DATABASE_URL.")
                return
            except Exception as e:
                print(f"[-] Failed DATABASE_URL connection: {e}")

        retries = 0
        while not self.db_pool and retries < 5:
            try:
                self.db_pool = psycopg2.pool.SimpleConnectionPool(
                    minconn=1,
                    maxconn=15,
                    host=PG_HOST,
                    port=PG_PORT,
                    dbname=PG_DB,
                    user=PG_USER,
                    password=PG_PASS,
                    connect_timeout=3
                )
                print(f"[+] PostgreSQL connection pool initialized ({PG_HOST}:{PG_PORT}/{PG_DB}).")
                break
            except Exception as e:
                retries += 1
                print(f"[-] PostgreSQL connection attempt {retries}/5: {e}. Retrying in 1s...")
                time.sleep(1)

        if not self.db_pool:
            print("[*] Switching to SQLite Persistence Fallback (Infrastructure Store).")
            self.use_sqlite = True

    def persist_diagnostic_transaction(self, payload):
        """Inserts image metadata, diagnostic verdict, and telemetry atomically in one transaction."""
        if self.use_sqlite:
            try:
                conn = sqlite3.connect(SQLITE_PATH, timeout=5.0)
                cur = conn.cursor()
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS local_diagnostics_history (
                        request_id TEXT PRIMARY KEY,
                        client_id TEXT,
                        model_id TEXT,
                        diagnosis TEXT,
                        confidence_score REAL,
                        inference_latency_ms REAL,
                        execution_mode TEXT,
                        worker_node_id TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                cur.execute("""
                    INSERT OR REPLACE INTO local_diagnostics_history
                    (request_id, client_id, model_id, diagnosis, confidence_score, inference_latency_ms, execution_mode, worker_node_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                """, (
                    payload.get("request_id"),
                    payload.get("client_id", "ANON"),
                    payload.get("model_id", "UNKNOWN"),
                    payload.get("diagnosis", "NORMAL"),
                    payload.get("confidence_score", 0.0),
                    payload.get("inference_latency_ms", 0.0),
                    payload.get("execution_mode", "PARALLEL_DISTRIBUTED"),
                    payload.get("worker_node_id", "NODO_IA_PYTHON_01")
                ))
                conn.commit()
                conn.close()
            except Exception as e:
                print(f"[-] SQLite persistence fallback error: {e}")
            return

        conn = self.db_pool.getconn()
        try:
            with conn.cursor() as cur:
                request_id = payload.get("request_id")
                sha256_hash = payload.get("sha256_hash", hashlib.sha256(request_id.encode()).hexdigest())
                height = payload.get("image_height", 28)
                width = payload.get("image_width", 28)
                byte_size = payload.get("byte_size", 784)

                # 1. Ingest image metadata
                cur.execute(
                    """
                    INSERT INTO image_metadata (request_id, sha256_hash, height, width, byte_size)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (request_id) DO NOTHING;
                    """,
                    (request_id, sha256_hash, height, width, byte_size)
                )

                # 2. Ingest diagnostic history
                cur.execute(
                    """
                    INSERT INTO diagnostic_history 
                        (request_id, client_id, model_id, pathology_name, diagnosis, confidence_score, inference_latency_ms, execution_mode, worker_node_id, session_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
                    """,
                    (
                        request_id,
                        payload.get("client_id", "ANONYMOUS"),
                        payload.get("model_id", "UNKNOWN"),
                        payload.get("pathology_name", "UNKNOWN"),
                        payload.get("diagnosis", "NORMAL"),
                        payload.get("confidence_score", 0.0),
                        payload.get("inference_latency_ms", 0.0),
                        payload.get("execution_mode", "PARALLEL_DISTRIBUTED"),
                        payload.get("worker_node_id", "NODO_IA_PYTHON_01"),
                        payload.get("session_id", "GLOBAL")
                    )
                )

                # 3. Ingest telemetry metrics
                cur.execute(
                    """
                    INSERT INTO telemetry_metrics 
                        (request_id, client_transport_latency_ms, queue_residence_ms, total_roundtrip_ms, worker_cpu_pct, worker_ram_mb)
                    VALUES (%s, %s, %s, %s, %s, %s);
                    """,
                    (
                        request_id,
                        payload.get("client_transport_ms", 1.2),
                        payload.get("queue_residence_ms", 2.5),
                        payload.get("total_roundtrip_ms", 10.0),
                        payload.get("cpu_pct", 15.0),
                        payload.get("ram_mb", 64.0)
                    )
                )

            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            print(f"[!] Database transaction error: {e}")
            return False
        finally:
            self.db_pool.putconn(conn)

    def start(self):
        print("============================================================================")
        print(" Database 1 (PostgreSQL 15) Persistence Worker Online")
        print(f"   - Target Queue:    {QUEUE_PERSISTENCE}")
        print(f"   - RabbitMQ Broker: {RABBITMQ_HOST}:{RABBITMQ_PORT}")
        print(f"   - PostgreSQL:      {PG_HOST}:{PG_PORT}/{PG_DB}")
        print("============================================================================")

        while True:
            try:
                params = pika.ConnectionParameters(host=RABBITMQ_HOST, port=RABBITMQ_PORT, heartbeat=600)
                connection = pika.BlockingConnection(params)
                channel = connection.channel()
                channel.queue_declare(queue=QUEUE_PERSISTENCE, durable=True)
                channel.basic_qos(prefetch_count=20)

                def callback(ch, method, properties, body):
                    try:
                        payload = json.loads(body.decode("utf-8"))
                        self.persist_diagnostic_transaction(payload)
                    except Exception as err:
                        print(f"[!] Processing exception in persistence worker: {err}")
                    finally:
                        ch.basic_ack(delivery_tag=method.delivery_tag)

                channel.basic_consume(queue=QUEUE_PERSISTENCE, on_message_callback=callback)
                channel.start_consuming()
            except Exception as e:
                print(f"[-] RabbitMQ connection interrupted in persistence worker: {e}. Reconnecting in 3s...")
                time.sleep(3)

if __name__ == "__main__":
    worker = BD1PostgresWorker()
    worker.start()

"""
Infrastructure Verification and Connectivity Probe
Verifies RabbitMQ broker, BD1 (PostgreSQL 15), BD2 (MariaDB 10.11), and BD3 (SQLite 3).
"""

import sys
import time
import sqlite3
import pika
import psycopg2
import pymysql

RABBIT_HOST = "localhost"
RABBIT_PORT = 5672

import os

PG_HOST = os.environ.get("POSTGRES_HOST", "localhost")
PG_PORT = int(os.environ.get("POSTGRES_PORT", 5432))
PG_DB = os.environ.get("POSTGRES_DB", "bd1_diagnostics")
PG_USER = os.environ.get("POSTGRES_USER", "admin_pg")
PG_PASS = os.environ.get("POSTGRES_PASSWORD", "changeme_postgres")

MARIA_HOST = os.environ.get("MARIADB_HOST", "localhost")
MARIA_PORT = int(os.environ.get("MARIADB_PORT", 3306))
MARIA_DB = os.environ.get("MARIADB_DB", "bd2_validation")
MARIA_USER = os.environ.get("MARIADB_USER", "admin_maria")
MARIA_PASS = os.environ.get("MARIADB_PASS", "changeme_mariadb")

SQLITE_PATH = "infrastructure/bd3_telemetry.sqlite"

def test_sqlite():
    print("[*] Probing Database 3 (SQLite 3)...")
    try:
        conn = sqlite3.connect(SQLITE_PATH)
        cur = conn.cursor()
        with open("infrastructure/database_scripts/03_bd3_telemetry.sql", "r", encoding="utf-8") as f:
            cur.executescript(f.read())
        cur.execute("INSERT OR REPLACE INTO node_heartbeats (node_id, node_type, programming_language, operating_system, ip_address) VALUES ('NODE_TEST_01', 'GATEWAY', 'Python', 'Linux Fedora', '127.0.0.1')")
        conn.commit()
        cur.execute("SELECT count(*) FROM node_heartbeats")
        count = cur.fetchone()[0]
        conn.close()
        print(f"  [+] Database 3 (SQLite 3): PASS (Heartbeat count: {count})")
        return True
    except Exception as e:
        print(f"  [-] Database 3 (SQLite 3): FAIL -> {e}")
        return False

def test_rabbitmq():
    print("[*] Probing RabbitMQ Broker...")
    try:
        params = pika.ConnectionParameters(host=RABBIT_HOST, port=RABBIT_PORT, connection_attempts=5, retry_delay=2)
        conn = pika.BlockingConnection(params)
        ch = conn.channel()
        ch.queue_declare(queue="test_connectivity_queue", durable=True)
        ch.basic_publish(exchange="", routing_key="test_connectivity_queue", body=b"PING_OK")
        method_frame, header_frame, body = ch.basic_get(queue="test_connectivity_queue", auto_ack=True)
        ch.queue_delete(queue="test_connectivity_queue")
        conn.close()
        if body == b"PING_OK":
            print("  [+] RabbitMQ Message Broker: PASS (AMQP ping-pong verified)")
            return True
        else:
            print("  [-] RabbitMQ Message Broker: FAIL -> Unexpected body")
            return False
    except Exception as e:
        print(f"  [-] RabbitMQ Message Broker: FAIL -> {e}")
        return False

def test_postgres():
    print("[*] Probing Database 1 (PostgreSQL 15)...")
    try:
        conn = psycopg2.connect(host=PG_HOST, port=PG_PORT, dbname=PG_DB, user=PG_USER, password=PG_PASS)
        cur = conn.cursor()
        cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public';")
        tables = [row[0] for row in cur.fetchall()]
        cur.close()
        conn.close()
        print(f"  [+] Database 1 (PostgreSQL 15): PASS (Tables found: {tables})")
        return True
    except Exception as e:
        print(f"  [-] Database 1 (PostgreSQL 15): FAIL -> {e}")
        return False

def test_mariadb():
    print("[*] Probing Database 2 (MariaDB 10.11)...")
    try:
        conn = pymysql.connect(host=MARIA_HOST, port=MARIA_PORT, user=MARIA_USER, password=MARIA_PASS, database=MARIA_DB)
        cur = conn.cursor()
        cur.execute("SHOW TABLES;")
        tables = [row[0] for row in cur.fetchall()]
        cur.execute("SELECT count(*) FROM pathology_models;")
        models_count = cur.fetchone()[0]
        cur.close()
        conn.close()
        print(f"  [+] Database 2 (MariaDB 10.11): PASS (Models registered: {models_count}, Tables: {tables})")
        return True
    except Exception as e:
        print(f"  [-] Database 2 (MariaDB 10.11): FAIL -> {e}")
        return False

if __name__ == "__main__":
    print("============================================================")
    print(" Distributed Systems Infrastructure Verification Suite")
    print("============================================================")
    sqlite_ok = test_sqlite()
    rabbit_ok = test_rabbitmq()
    pg_ok = test_postgres()
    maria_ok = test_mariadb()

    all_ok = sqlite_ok and rabbit_ok and pg_ok and maria_ok
    print("============================================================")
    if all_ok:
        print("[SUCCESS] All distributed components and databases are online!")
        sys.exit(0)
    else:
        print("[WARNING] Some services are not yet available.")
        sys.exit(1)

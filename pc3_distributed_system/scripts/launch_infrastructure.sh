#!/usr/bin/env bash
# ============================================================================
# Launch Script for Distributed Infrastructure (RabbitMQ, BD1, and BD2)
# Handles native host RabbitMQ service or containerized instance seamlessly
# ============================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
INFRA_DIR="${ROOT_DIR}/infrastructure"

# Detect container runtime
if command -v podman &>/dev/null; then
    CONTAINER_ENGINE="podman"
elif command -v docker &>/dev/null; then
    CONTAINER_ENGINE="docker"
else
    echo "[!] Error: Neither podman nor docker was found on the system." >&2
    exit 1
fi

echo "============================================================================"
echo " Starting Distributed System Infrastructure using: ${CONTAINER_ENGINE}"
echo "============================================================================"

# Create network if not existing
if ! ${CONTAINER_ENGINE} network exists pc3_network 2>/dev/null; then
    echo "[+] Creating container network 'pc3_network'..."
    ${CONTAINER_ENGINE} network create pc3_network || true
fi

# 1. RabbitMQ Message Broker Check
if nc -z 127.0.0.1 5672 2>/dev/null || timeout 1 bash -c "</dev/tcp/127.0.0.1/5672" 2>/dev/null; then
    echo "[+] RabbitMQ is already running on host port 5672. Utilizing existing broker instance."
else
    if ${CONTAINER_ENGINE} ps -a --format '{{.Names}}' | grep -q '^pc3_rabbitmq_broker$'; then
        echo "[*] pc3_rabbitmq_broker container exists. Starting..."
        ${CONTAINER_ENGINE} start pc3_rabbitmq_broker
    else
        echo "[+] Launching RabbitMQ Message Broker in container (ports 5672, 15672)..."
        ${CONTAINER_ENGINE} run -d \
            --name pc3_rabbitmq_broker \
            --network pc3_network \
            -p 5672:5672 \
            -p 15672:15672 \
            -e RABBITMQ_DEFAULT_USER=guest \
            -e RABBITMQ_DEFAULT_PASS=guest \
            docker.io/library/rabbitmq:3-management-alpine
    fi
fi

# 2. Database 1: PostgreSQL 15 (Alpine Linux)
if ${CONTAINER_ENGINE} ps -a --format '{{.Names}}' | grep -q '^pc3_postgres_bd1$'; then
    echo "[*] pc3_postgres_bd1 container already exists. Ensuring it is started..."
    ${CONTAINER_ENGINE} start pc3_postgres_bd1
else
    echo "[+] Launching Database 1 (PostgreSQL 15 on Alpine Linux, port 5432)..."
    ${CONTAINER_ENGINE} run -d \
        --name pc3_postgres_bd1 \
        --network pc3_network \
        -p 5432:5432 \
        -e POSTGRES_DB="${POSTGRES_DB:-bd1_diagnostics}" \
        -e POSTGRES_USER="${POSTGRES_USER:-admin_pg}" \
        -e POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-changeme_postgres}" \
        -v "${INFRA_DIR}/database_scripts/01_bd1_postgres.sql:/docker-entrypoint-initdb.d/01_init.sql:Z,ro" \
        docker.io/library/postgres:15-alpine
fi

# 3. Database 2: MariaDB 10.11 (Debian-based)
if ${CONTAINER_ENGINE} ps -a --format '{{.Names}}' | grep -q '^pc3_mariadb_bd2$'; then
    echo "[*] pc3_mariadb_bd2 container already exists. Ensuring it is started..."
    ${CONTAINER_ENGINE} start pc3_mariadb_bd2
else
    echo "[+] Launching Database 2 (MariaDB 10.11, port 3306)..."
    ${CONTAINER_ENGINE} run -d \
        --name pc3_mariadb_bd2 \
        --network pc3_network \
        -p 3306:3306 \
        -e MYSQL_DATABASE="${MARIADB_DB:-bd2_validation}" \
        -e MYSQL_USER="${MARIADB_USER:-admin_maria}" \
        -e MYSQL_PASSWORD="${MARIADB_PASS:-changeme_mariadb}" \
        -e MYSQL_ROOT_PASSWORD="${MARIADB_ROOT_PASSWORD:-changeme_mariadb_root}" \
        -v "${INFRA_DIR}/database_scripts/02_bd2_mariadb.sql:/docker-entrypoint-initdb.d/01_init.sql:Z,ro" \
        docker.io/library/mariadb:10.11
fi

echo "============================================================================"
echo "[+] Distributed infrastructure check completed."
echo "    - RabbitMQ AMQP:        amqp://localhost:5672"
echo "    - BD1 (PostgreSQL 15):  localhost:5432 (db: bd1_diagnostics, user: admin_pg)"
echo "    - BD2 (MariaDB 10.11):  localhost:3306 (db: bd2_validation, user: admin_maria)"
echo "============================================================================"

#!/usr/bin/env bash
# ==============================================================================
# AI Cubes — Cloud Container Startup Entrypoint
# Initializes RabbitMQ, validates pre-compiled binaries, and launches cluster.
# ==============================================================================

set -e

echo "============================================================================"
echo " BOOTING AI CUBES INFERENCE CLUSTER"
echo "============================================================================"

# 1. Start RabbitMQ Broker Service
echo "[1/3] Starting RabbitMQ Broker daemon..."
service rabbitmq-server start || rabbitmq-server -detached

# Wait for RabbitMQ readiness (max 30s)
for i in {1..30}; do
    if rabbitmqctl status >/dev/null 2>&1; then
        echo "  [✓] RabbitMQ Broker online and healthy!"
        break
    fi
    sleep 1
done

# 2. Verify Telemetry SQLite database
echo "[2/3] Initializing SQLite Telemetry store..."
mkdir -p /app/pc3_distributed_system/infrastructure
if [ ! -f /app/pc3_distributed_system/infrastructure/bd3_telemetry.sqlite ]; then
    sqlite3 /app/pc3_distributed_system/infrastructure/bd3_telemetry.sqlite < /app/pc3_distributed_system/infrastructure/database_scripts/03_bd3_telemetry.sql || true
fi

# 3. Launch Cluster Orchestrator with all 20 Cubes + Central Gateway
echo "[3/3] Launching Distributed Multi-Language Cluster..."
echo "  [*] Gateway HTTP Port: ${PORT:-8080}"
echo "  [*] Gateway binding:  0.0.0.0:${PORT:-8080}"
echo "============================================================================"

exec python3 /app/pc3_distributed_system/scripts/launch_distributed_cluster.py

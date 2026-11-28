#!/usr/bin/env bash
# ============================================================================
# Stop Script for Distributed Infrastructure Containers
# ============================================================================

set -e

if command -v podman &>/dev/null; then
    CONTAINER_ENGINE="podman"
elif command -v docker &>/dev/null; then
    CONTAINER_ENGINE="docker"
else
    echo "[!] Error: Neither podman nor docker found." >&2
    exit 1
fi

echo "[-] Stopping Distributed Infrastructure Containers..."
${CONTAINER_ENGINE} stop pc3_rabbitmq_broker pc3_postgres_bd1 pc3_mariadb_bd2 pc3_debian_worker_csharp 2>/dev/null || true
echo "[+] All containers stopped successfully."

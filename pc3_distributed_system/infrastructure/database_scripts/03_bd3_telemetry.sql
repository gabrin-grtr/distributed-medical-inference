-- ============================================================================
-- Database 3 (BD3) Schema: SQLite 3
-- Distributed Cluster Telemetry, Cube Heartbeats, and Dynamic Health Monitor
-- ============================================================================

CREATE TABLE IF NOT EXISTS node_heartbeats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    node_id TEXT UNIQUE NOT NULL,
    node_type TEXT NOT NULL,
    programming_language TEXT NOT NULL,
    operating_system TEXT NOT NULL,
    ip_address TEXT NOT NULL,
    concurrency_threads INTEGER NOT NULL DEFAULT 4,
    health_status TEXT NOT NULL DEFAULT 'HEALTHY',
    tasks_processed INTEGER NOT NULL DEFAULT 0,
    last_heartbeat TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS queue_telemetry (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    queue_name TEXT NOT NULL,
    messages_ready INTEGER NOT NULL DEFAULT 0,
    messages_unacknowledged INTEGER NOT NULL DEFAULT 0,
    active_consumers INTEGER NOT NULL DEFAULT 0,
    polled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_node_health ON node_heartbeats(health_status);
CREATE INDEX IF NOT EXISTS idx_node_heartbeat ON node_heartbeats(last_heartbeat);

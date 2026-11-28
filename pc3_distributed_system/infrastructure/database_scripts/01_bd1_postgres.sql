-- ============================================================================
-- Database 1 (BD1) Schema: PostgreSQL 15
-- Primary Diagnostic Ingestion, Image Metadata, and Clinical History Store
-- ============================================================================

-- Table: image_metadata
-- Stores physical and cryptographic descriptors of incoming diagnostic imagery
CREATE TABLE IF NOT EXISTS image_metadata (
    id SERIAL PRIMARY KEY,
    request_id VARCHAR(64) UNIQUE NOT NULL,
    sha256_hash VARCHAR(64) NOT NULL,
    height INT NOT NULL,
    width INT NOT NULL,
    channels INT NOT NULL DEFAULT 1,
    file_format VARCHAR(32) NOT NULL DEFAULT 'RAW_GRAYSCALE',
    byte_size INT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table: diagnostic_history
-- Records inference verdicts, confidence ratings, and node allocations
CREATE TABLE IF NOT EXISTS diagnostic_history (
    id SERIAL PRIMARY KEY,
    request_id VARCHAR(64) NOT NULL,
    client_id VARCHAR(64) NOT NULL,
    model_id VARCHAR(64) NOT NULL,
    pathology_name VARCHAR(128) NOT NULL,
    diagnosis VARCHAR(64) NOT NULL,
    confidence_score NUMERIC(6, 5) NOT NULL,
    inference_latency_ms NUMERIC(10, 3) NOT NULL,
    execution_mode VARCHAR(32) NOT NULL DEFAULT 'PARALLEL_DISTRIBUTED',
    worker_node_id VARCHAR(64) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_image_metadata FOREIGN KEY (request_id) 
        REFERENCES image_metadata(request_id) ON DELETE CASCADE
);

-- Table: telemetry_metrics
-- Captures computational overhead, queue residence time, and system throughput
CREATE TABLE IF NOT EXISTS telemetry_metrics (
    id SERIAL PRIMARY KEY,
    request_id VARCHAR(64) NOT NULL,
    client_transport_latency_ms NUMERIC(10, 3) NOT NULL,
    queue_residence_ms NUMERIC(10, 3) NOT NULL,
    total_roundtrip_ms NUMERIC(10, 3) NOT NULL,
    worker_cpu_pct NUMERIC(5, 2) DEFAULT 0.0,
    worker_ram_mb NUMERIC(8, 2) DEFAULT 0.0,
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Operational Performance Indexes
CREATE INDEX IF NOT EXISTS idx_diag_client ON diagnostic_history(client_id);
CREATE INDEX IF NOT EXISTS idx_diag_model ON diagnostic_history(model_id);
CREATE INDEX IF NOT EXISTS idx_diag_created ON diagnostic_history(created_at);
CREATE INDEX IF NOT EXISTS idx_meta_hash ON image_metadata(sha256_hash);
CREATE INDEX IF NOT EXISTS idx_telem_req ON telemetry_metrics(request_id);

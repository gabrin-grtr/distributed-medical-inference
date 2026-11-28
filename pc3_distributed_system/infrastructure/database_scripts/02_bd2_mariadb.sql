-- ============================================================================
-- Database 2 (BD2) Schema: MariaDB 10.11 / MySQL 8
-- Client Authorization, Token Validation, Quota Throttling, and Model Catalog
-- ============================================================================

-- Table: authorized_clients
-- Stores registered client terminals and cryptographic access tokens
CREATE TABLE IF NOT EXISTS authorized_clients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    client_id VARCHAR(64) UNIQUE NOT NULL,
    client_name VARCHAR(128) NOT NULL,
    auth_token VARCHAR(128) NOT NULL,
    client_type ENUM('ANDROID', 'DESKTOP', 'WEB', 'BENCHMARK', 'INTERNAL') NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    rate_limit_per_minute INT DEFAULT 300,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: pathology_models
-- Clinical registry of the 10 diagnostic convolutional networks
CREATE TABLE IF NOT EXISTS pathology_models (
    model_id VARCHAR(64) PRIMARY KEY,
    pathology_name VARCHAR(128) NOT NULL,
    anatomical_region VARCHAR(64) NOT NULL,
    imaging_modality VARCHAR(64) NOT NULL,
    input_dimension INT NOT NULL DEFAULT 28,
    minimum_confidence_threshold DECIMAL(5, 4) DEFAULT 0.6000,
    is_active BOOLEAN DEFAULT TRUE,
    description TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: validation_audits
-- Logs verification transactions evaluated by the C# validation worker
CREATE TABLE IF NOT EXISTS validation_audits (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    request_id VARCHAR(64) NOT NULL,
    client_id VARCHAR(64) NOT NULL,
    model_id VARCHAR(64) NOT NULL,
    validation_status ENUM('APPROVED', 'REJECTED') NOT NULL,
    rejection_reason VARCHAR(255) DEFAULT 'NONE',
    source_address VARCHAR(45) DEFAULT '127.0.0.1',
    evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_audit_client (client_id),
    INDEX idx_audit_status (validation_status),
    INDEX idx_audit_eval (evaluated_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Seed Data: Authorized Clients
INSERT INTO authorized_clients (client_id, client_name, auth_token, client_type, rate_limit_per_minute)
VALUES
('CLI_ANDROID_MOB_01', 'Android Mobile Radiologist Terminal', 'TOKEN_ANDROID_SECURE_7719', 'ANDROID', 200),
('CLI_ANDROID_WORKSTATION', 'Android Mobile Radiologist Terminal', 'TOKEN_ANDROID_SECURE_7719', 'ANDROID', 200),
('CLI_DESKTOP_RAD_01', 'Java Desktop Diagnostic Workstation', 'TOKEN_DESKTOP_SECURE_8832', 'DESKTOP', 600),
('CLI_DESKTOP_WORKSTATION', 'Python Desktop Clinical Workstation', 'TOKEN_DESKTOP_SECURE_8832', 'DESKTOP', 600),
('CLI_DESKTOP_JAVA_WORKSTATION', 'Java Desktop Diagnostic Workstation', 'TOKEN_DESKTOP_SECURE_8832', 'DESKTOP', 600),
('CLI_WEB_CLINIC_01', 'Web Hospital Consultation Portal',   'TOKEN_WEB_SECURE_9941',     'WEB',     400),
('CLI_WEB_WORKSTATION', 'Web Hospital Consultation Portal',   'TOKEN_WEB_SECURE_9914',     'WEB',     400),
('CLI_BENCH_TEST_01', '1000-Transaction Saturation Runner', 'TOKEN_BENCH_SECURE_0001',   'BENCHMARK', 5000),
('CLI_BENCHMARK_SUITE', 'Cluster Performance Benchmark Runner', 'TOKEN_BENCH_SECURE_0001', 'BENCHMARK', 5000)
ON DUPLICATE KEY UPDATE is_active = TRUE;

-- Seed Data: Top 10 High-Impact Clinical Pathology Models
INSERT INTO pathology_models (model_id, pathology_name, anatomical_region, imaging_modality, input_dimension, minimum_confidence_threshold, description)
VALUES
('MODEL_01_PNEUMONIA',    'Pneumonia & Consolidation',        'Chest',           'X-Ray Radiography', 28, 0.6000, 'Alveolar consolidation and interstitial opacities in lung fields'),
('MODEL_02_MELANOMA',     'Melanoma & Dysplastic Nevi',       'Skin (Dermis)',   'Dermoscopy',        28, 0.6500, 'Asymmetric melanocytic lesions with irregular borders and variegation'),
('MODEL_03_GLIOMA',       'Brain Glioma & Neoplasms',         'Brain / Cranium', 'MRI T1/T2 Axial',   28, 0.6500, 'Focal mass lesions with hyperintense margins and mass effect'),
('MODEL_04_RETINOPATHY',  'Diabetic Retinopathy',             'Retina / Eye',    'Fundus Camera',     28, 0.6000, 'Retinal microaneurysms, cotton wool spots, and hard exudates'),
('MODEL_05_CARCINOMA',    'Breast Carcinoma & Masses',        'Breast Parenchyma','Mammography',      28, 0.6500, 'Spiculated parenchymal architectural distortion and calcifications'),
('MODEL_06_FRACTURE',     'Musculoskeletal Fractures',        'Extremities',     'X-Ray Radiography', 28, 0.6000, 'Cortical bone disruption and radiolucent fracture lines'),
('MODEL_07_COVID19',      'COVID-19 Viral Pneumonitis',       'Chest / Lungs',   'Chest CT / X-Ray',  28, 0.6500, 'Peripheral bilateral ground-glass opacities and consolidation'),
('MODEL_08_NEPHROLITH',   'Nephrolithiasis & Renal Cysts',    'Kidneys / Abdomen','Ultrasound / CT',   28, 0.6000, 'Acoustic shadowing hyperechoic calculi and parenchymal cysts'),
('MODEL_09_STEATOSIS',    'Hepatic Steatosis (Fatty Liver)',  'Liver / Hepatic', 'Abdominal US',      28, 0.6000, 'Diffuse hepatic parenchymal hyperechogenicity with sound attenuation'),
('MODEL_10_DENTAL_CARIES','Dental Caries & Radiolucency',     'Dentition / Jaw', 'Panoramic X-Ray',   28, 0.6000, 'Enamel-dentin demineralization and periapical bone absorption')
ON DUPLICATE KEY UPDATE is_active = TRUE;

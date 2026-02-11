-- =============================================================================
-- HCCVN AI Platform - PostgreSQL Database Initialization (Pure SQL)
-- =============================================================================

-- Create databases
CREATE DATABASE IF NOT EXISTS ai_procedure_db
    ENCODING = 'UTF8';

CREATE DATABASE IF NOT EXISTS bls_db
    ENCODING = 'UTF8';

CREATE DATABASE IF NOT EXISTS hccvn_auth
    ENCODING = 'UTF8';

-- Connect to auth database to create tables
\connect hccvn_auth

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index on username
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- Connect to ai_procedure_db
\connect ai_procedure_db

-- Document uploads table
CREATE TABLE IF NOT EXISTS documents (
    id SERIAL PRIMARY KEY,
    filename VARCHAR(255) NOT NULL,
    file_size BIGINT NOT NULL,
    upload_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'uploaded',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Document analysis results
CREATE TABLE IF NOT EXISTS analysis_results (
    id SERIAL PRIMARY KEY,
    document_id INTEGER REFERENCES documents(id) ON DELETE CASCADE,
    analysis_type VARCHAR(100) NOT NULL,
    result_data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_documents_upload_timestamp ON documents(upload_timestamp);
CREATE INDEX IF NOT EXISTS idx_analysis_results_doc_id ON analysis_results(document_id);

-- Connect to bls_db
\connect bls_db

-- Business licensing records
CREATE TABLE IF NOT EXISTS licenses (
    id SERIAL PRIMARY KEY,
    license_number VARCHAR(100) UNIQUE NOT NULL,
    business_name VARCHAR(255) NOT NULL,
    license_type VARCHAR(100) NOT NULL,
    issue_date DATE NOT NULL,
    expiration_date DATE NOT NULL,
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_licenses_business_name ON licenses(business_name);
CREATE INDEX IF NOT EXISTS idx_licenses_status ON licenses(status);
CREATE INDEX IF NOT EXISTS idx_licenses_expiration_date ON licenses(expiration_date);

-- Insert sample data
INSERT INTO licenses (license_number, business_name, license_type, issue_date, expiration_date, status)
VALUES 
    ('BL-2024-001', 'Tech Solutions Corp', 'Software Development', '2024-01-01', '2025-12-31', 'active'),
    ('BL-2024-002', 'Data Analytics Inc', 'Data Services', '2024-02-15', '2025-12-31', 'active'),
    ('BL-2024-003', 'Cloud Services Ltd', 'Cloud Infrastructure', '2024-03-20', '2025-12-31', 'active')
ON CONFLICT DO NOTHING;

COMMIT;

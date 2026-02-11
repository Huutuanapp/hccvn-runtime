# GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
-- =============================================================================
-- HCCVN AI Platform - PostgreSQL Database Initialization
-- =============================================================================

-- Create databases
CREATE DATABASE ai_procedure_db
    WITH
    ENCODING = 'UTF8'
    LC_COLLATE = 'en_US.UTF-8'
    LC_CTYPE = 'en_US.UTF-8';

CREATE DATABASE bls_db
    WITH
    ENCODING = 'UTF8'
    LC_COLLATE = 'en_US.UTF-8'
    LC_CTYPE = 'en_US.UTF-8';

CREATE DATABASE hccvn_auth
    WITH
    ENCODING = 'UTF8'
    LC_COLLATE = 'en_US.UTF-8'
    LC_CTYPE = 'en_US.UTF-8'
    TEMPLATE = template0;

-- =============================================================================
-- AI PROCEDURE DATABASE SCHEMA
-- =============================================================================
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

CREATE INDEX idx_documents_upload_timestamp ON documents(upload_timestamp);
CREATE INDEX idx_analysis_results_document_id ON analysis_results(document_id);
CREATE INDEX idx_analysis_results_created_at ON analysis_results(created_at);

-- =============================================================================
-- BUSINESS LICENSING DATABASE SCHEMA
-- =============================================================================
\connect bls_db

-- Procedures table
CREATE TABLE IF NOT EXISTS procedures (
    id SERIAL PRIMARY KEY,
    code VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    category VARCHAR(100),
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Procedure requirements
CREATE TABLE IF NOT EXISTS requirements (
    id SERIAL PRIMARY KEY,
    procedure_id INTEGER REFERENCES procedures(id) ON DELETE CASCADE,
    requirement_text TEXT NOT NULL,
    is_required BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_procedures_code ON procedures(code);
CREATE INDEX idx_procedures_status ON procedures(status);
CREATE INDEX idx_requirements_procedure_id ON requirements(procedure_id);

-- =============================================================================
-- GRANT PERMISSIONS
-- =============================================================================
-- Note: User 'hccvn_user' should already exist from POSTGRES_USER
-- If additional users needed, uncomment and modify:
-- CREATE USER app_read_only WITH PASSWORD 'read_only_password';
-- GRANT CONNECT ON DATABASE ai_procedure_db TO app_read_only;
-- GRANT CONNECT ON DATABASE bls_db TO app_read_only;
-- GRANT USAGE ON SCHEMA public TO app_read_only;
-- GRANT SELECT ON ALL TABLES IN SCHEMA public TO app_read_only;

# GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
-- File Path: services/ai-procedure-service/app/db/migrations/001_initial_schema.sql
-- Purpose (EN): Initialize AI Procedure Service database tables (documents, ai_procedures, workflow_templates, training_data).
-- Purpose (VI): Khởi tạo các bảng cơ sở dữ liệu cho Dịch vụ Thủ tục AI (documents, ai_procedures, workflow_templates, training_data).

CREATE TABLE IF NOT EXISTS documents (
    id UUID PRIMARY KEY,
    filename VARCHAR(255) NOT NULL,
    content_type VARCHAR(100),
    file_path TEXT NOT NULL,
    ocr_text TEXT,
    procedure_hint VARCHAR(100),
    analysis_status VARCHAR(50) DEFAULT 'PENDING',
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS ai_procedures (
    id UUID PRIMARY KEY,
    procedure_code VARCHAR(100) NOT NULL,
    request_id VARCHAR(100) NOT NULL,
    ai_summary JSONB,
    legal_mapping JSONB,
    workflow_steps JSONB,
    document_id UUID,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS workflow_templates (
    id UUID PRIMARY KEY,
    procedure_code VARCHAR(100) NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    steps JSONB NOT NULL,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS training_data (
    id UUID PRIMARY KEY,
    document_id VARCHAR(255) NOT NULL,
    procedure_code VARCHAR(100) NOT NULL,
    labels JSONB NOT NULL,
    quality_score DOUBLE PRECISION,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW()
);

-- Note: indexes and FKs can be added in later migrations when models stabilize.

-- =============================================================================
-- HCCVN AI Platform - PostgreSQL Database Initialization
-- =============================================================================

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Create ai_procedure_db database
CREATE DATABASE IF NOT EXISTS ai_procedure_db
    OWNER prod_db_user
    ENCODING = 'UTF8'
    TEMPLATE template0;

-- Create bls_db database
CREATE DATABASE IF NOT EXISTS bls_db
    OWNER prod_db_user
    ENCODING = 'UTF8'
    TEMPLATE template0;

-- Create hccvn_auth database
CREATE DATABASE IF NOT EXISTS hccvn_auth
    OWNER prod_db_user
    ENCODING = 'UTF8'
    TEMPLATE template0;

\connect hccvn_ai_prod prod_db_user

-- ============================================================
-- Auth Tables
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_is_active ON users(is_active);

-- Audit logs
CREATE TABLE IF NOT EXISTS audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100) NOT NULL,
    resource_id VARCHAR(100),
    changes JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at);

-- ============================================================
-- Business Licensing Tables
-- ============================================================
CREATE TABLE IF NOT EXISTS licenses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    license_number VARCHAR(100) UNIQUE NOT NULL,
    business_name VARCHAR(255) NOT NULL,
    business_type VARCHAR(100),
    license_type VARCHAR(100) NOT NULL,
    issue_date DATE NOT NULL,
    expiration_date DATE NOT NULL,
    status VARCHAR(50) DEFAULT 'active',
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_licenses_business_name ON licenses(business_name);
CREATE INDEX IF NOT EXISTS idx_licenses_status ON licenses(status);
CREATE INDEX IF NOT EXISTS idx_licenses_expiration_date ON licenses(expiration_date);
CREATE INDEX IF NOT EXISTS idx_licenses_license_number ON licenses(license_number);

-- License renewal tracking
CREATE TABLE IF NOT EXISTS license_renewals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    license_id UUID REFERENCES licenses(id) ON DELETE CASCADE,
    renewal_date DATE NOT NULL,
    expiration_date DATE NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_license_renewals_license_id ON license_renewals(license_id);

-- Policy rules
CREATE TABLE IF NOT EXISTS policy_rules (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    rule_name VARCHAR(255) NOT NULL,
    rule_type VARCHAR(100) NOT NULL,
    description TEXT,
    rule_definition JSONB NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    priority INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_policy_rules_is_active ON policy_rules(is_active);
CREATE INDEX IF NOT EXISTS idx_policy_rules_rule_type ON policy_rules(rule_type);

-- Insert sample data
INSERT INTO users (username, email, password_hash, is_admin) 
VALUES 
    ('admin', 'admin@hccvn.local', 'hashed_password_here', TRUE),
    ('operator', 'operator@hccvn.local', 'hashed_password_here', FALSE)
ON CONFLICT (username) DO NOTHING;

INSERT INTO licenses (license_number, business_name, license_type, issue_date, expiration_date)
VALUES 
    ('BL-2024-001', 'Tech Solutions Corp', 'Software Development', '2024-01-01', '2025-12-31'),
    ('BL-2024-002', 'Data Analytics Inc', 'Data Services', '2024-02-15', '2025-12-31'),
    ('BL-2024-003', 'Cloud Services Ltd', 'Cloud Infrastructure', '2024-03-20', '2025-12-31')
ON CONFLICT (license_number) DO NOTHING;

INSERT INTO policy_rules (rule_name, rule_type, rule_definition, priority)
VALUES 
    ('Max Users', 'capacity', '{"max_users": 1000}'::JSONB, 1),
    ('Business Hours Only', 'access', '{"hours": "9-17", "days": "Mon-Fri"}'::JSONB, 2)
ON CONFLICT DO NOTHING;

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO prod_db_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO prod_db_user;
GRANT USAGE ON SCHEMA public TO prod_db_user;

COMMIT;

-- Create additional databases
CREATE DATABASE IF NOT EXISTS hccvn_auth;
CREATE DATABASE IF NOT EXISTS ai_procedure_db;
CREATE DATABASE IF NOT EXISTS bls_db;

-- Connect to hccvn database and create tables
\connect hccvn

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- Business Licenses table
CREATE TABLE IF NOT EXISTS licenses (
    id SERIAL PRIMARY KEY,
    license_number VARCHAR(100) UNIQUE NOT NULL,
    business_name VARCHAR(255) NOT NULL,
    license_type VARCHAR(100) NOT NULL,
    issue_date DATE,
    expiration_date DATE,
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_licenses_business_name ON licenses(business_name);
CREATE INDEX IF NOT EXISTS idx_licenses_status ON licenses(status);
CREATE INDEX IF NOT EXISTS idx_licenses_expiration_date ON licenses(expiration_date);

-- Policy rules table
CREATE TABLE IF NOT EXISTS policy_rules (
    id SERIAL PRIMARY KEY,
    rule_name VARCHAR(255) NOT NULL,
    rule_type VARCHAR(100) NOT NULL,
    rule_definition JSONB,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_policy_rules_rule_type ON policy_rules(rule_type);

-- Audit logs table
CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100),
    resource_id VARCHAR(100),
    user_id INTEGER REFERENCES users(id),
    changes JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at);

-- Insert sample licenses
INSERT INTO licenses (license_number, business_name, license_type, issue_date, expiration_date, status)
VALUES 
    ('BL-2024-001', 'Tech Solutions Corp', 'Software Development', '2024-01-01', '2025-12-31', 'active'),
    ('BL-2024-002', 'Data Analytics Inc', 'Data Services', '2024-02-15', '2025-12-31', 'active'),
    ('BL-2024-003', 'Cloud Services Ltd', 'Cloud Infrastructure', '2024-03-20', '2025-12-31', 'active')
ON CONFLICT (license_number) DO NOTHING;

-- Insert sample policy rules
INSERT INTO policy_rules (rule_name, rule_type, rule_definition, is_active)
VALUES 
    ('Max Users', 'capacity', '{"max_users": 1000}'::JSONB, TRUE),
    ('Business Hours Only', 'access', '{"hours": "9-17", "days": "Mon-Fri"}'::JSONB, TRUE)
ON CONFLICT DO NOTHING;

-- Insert sample users
INSERT INTO users (username, email, password_hash, is_active)
VALUES 
    ('admin', 'admin@hccvn.local', 'hashed_password_123', TRUE),
    ('operator', 'operator@hccvn.local', 'hashed_password_456', TRUE)
ON CONFLICT (username) DO NOTHING;

COMMIT;

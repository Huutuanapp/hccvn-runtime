-- Create users table for HCCVN-AI Auth Service
-- This matches the SQLAlchemy model in auth-service

CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    roles JSONB DEFAULT '["user"]'::jsonb,
    is_active BOOLEAN DEFAULT true,
    is_verified BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    metadata JSONB DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_is_active ON users(is_active);

-- Insert test admin user
-- Email: admin@hccvn.vn
-- Password: Admin@123456 (bcrypt hash with cost=12)
INSERT INTO users (
    id,
    email,
    hashed_password,
    full_name,
    roles,
    is_active,
    is_verified
) VALUES (
    'a0000000-0000-0000-0000-000000000001',
    'admin@hccvn.vn',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqgdgLwDAa',
    'Admin User',
    '["admin", "user"]'::jsonb,
    true,
    true
)
ON CONFLICT (email) DO NOTHING;

-- Verify
SELECT id, email, full_name, roles, is_active, is_verified 
FROM users 
WHERE email = 'admin@hccvn.vn';

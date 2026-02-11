-- Drop and recreate users table with correct schema
-- Matches auth-service SQLAlchemy model

DROP TABLE IF EXISTS users CASCADE;

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT FALSE NOT NULL,
    is_verified BOOLEAN DEFAULT FALSE NOT NULL,
    reset_token VARCHAR(255) UNIQUE,
    reset_token_expires TIMESTAMP,
    role VARCHAR(50) DEFAULT 'RECEIVER' NOT NULL,
    totp_secret VARCHAR(255),
    totp_enabled BOOLEAN DEFAULT FALSE NOT NULL,
    totp_backup_codes VARCHAR(1000),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- Create indexes
CREATE INDEX ix_users_email ON users(email);
CREATE INDEX ix_users_reset_token ON users(reset_token);
CREATE INDEX ix_users_role ON users(role);
CREATE INDEX ix_users_email_active ON users(email, is_active);

-- Insert test admin user
-- Email: admin@hccvn.vn
-- Password: Admin@123456 (bcrypt hash)
INSERT INTO users (
    email,
    password_hash,
    is_active,
    is_verified,
    role
) VALUES (
    'admin@hccvn.vn',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqgdgLwDAa',
    TRUE,
    TRUE,
    'ADMIN'
);

-- Verify
SELECT id, email, is_active, is_verified, role, created_at
FROM users
WHERE email = 'admin@hccvn.vn';

-- Insert Test Admin User
-- Password: Admin@123456 (hashed with bcrypt)
-- This script is safe to run multiple times (uses ON CONFLICT DO NOTHING)

INSERT INTO users (
    id,
    email, 
    hashed_password,
    full_name,
    roles,
    is_active,
    is_verified,
    created_at,
    updated_at
) VALUES (
    'a0000000-0000-0000-0000-000000000001',
    'admin@hccvn.vn',
    -- Bcrypt hash of 'Admin@123456' (cost=12)
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqgdgLwDAa',
    'Admin User',
    '["admin", "user"]'::jsonb,
    true,
    true,
    NOW(),
    NOW()
)
ON CONFLICT (email) DO NOTHING;

-- Verify insertion
SELECT id, email, full_name, roles, is_active, is_verified, created_at
FROM users
WHERE email = 'admin@hccvn.vn';

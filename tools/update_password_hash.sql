-- Update test user password hash
-- New hash generated with direct bcrypt (not passlib)
UPDATE users 
SET password_hash = '$2b$12$an0aUZ6/x3gk6Nejw8bE5emDg1qsXXf3SAht//8QMOJQyd2SdujYC'
WHERE email = 'admin@hccvn.vn';

SELECT id, email, password_hash 
FROM users 
WHERE email = 'admin@hccvn.vn';

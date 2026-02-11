#!/bin/bash
# sync_users_verify.sh
# Verification script for user sync

echo "=========================================="
echo "USER SYNC VERIFICATION"
echo "=========================================="

# Check auth-service users
echo ""
echo "1. Checking auth-service users..."
docker exec hccvn-postgres psql -U hccvn_user -d hccvn_auth -c "
SELECT COUNT(*) as auth_users_count FROM users;
" || echo "Failed to count auth users"

# Check user-service profiles
echo ""
echo "2. Checking user-service user_profiles..."
docker exec hccvn-postgres psql -U hccvn_user -d hccvn -c "
SELECT COUNT(*) as userservice_profiles_count FROM user_profiles;
" || echo "Table not yet created or query failed"

# Show sample users
echo ""
echo "3. Sample users in user_profiles..."
docker exec hccvn-postgres psql -U hccvn_user -d hccvn -c "
SELECT user_id, email, role, created_at FROM user_profiles LIMIT 5;
" || echo "Could not fetch samples"

echo ""
echo "=========================================="

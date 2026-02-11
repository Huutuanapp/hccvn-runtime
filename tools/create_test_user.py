#!/usr/bin/env python3
# ============================================
# File: hccvn-runtime/tools/create_test_user.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sys, hashlib, uuid, datetime, psycopg2, psycopg2.extras
# Imports (VI): sys, hashlib, uuid, datetime, psycopg2, psycopg2.extras
# Functions (EN): hash_password, create_test_user
# Functions (VI): hash_password, create_test_user
# Classes (EN): none
# Classes (VI): none
# Variables (EN): DB_CONFIG, TEST_USER
# Variables (VI): DB_CONFIG, TEST_USER
# ============================================
#!/usr/bin/env python3
#!/usr/bin/env python3
"""
Create Test User for HCCVN-AI System
Inserts test user directly into PostgreSQL database
"""

import sys
import hashlib
import uuid
from datetime import datetime
import psycopg2
from psycopg2.extras import Json

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'hccvn_db',
    'user': 'postgres',
    'password': 'postgres123'
}

# Test user data
TEST_USER = {
    'email': 'admin@hccvn.vn',
    'password': 'Admin@123456',  # Will be hashed
    'full_name': 'Admin User',
    'roles': ['admin', 'user'],
    'is_active': True,
    'is_verified': True
}

def hash_password(password: str) -> str:
    """Hash password using SHA256 (match auth service implementation)"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_test_user():
    """Insert test user into database"""
    try:
        # Connect to database
        print(f"Connecting to database at {DB_CONFIG['host']}:{DB_CONFIG['port']}...")
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Check if user already exists
        cursor.execute("SELECT id, email FROM users WHERE email = %s", (TEST_USER['email'],))
        existing_user = cursor.fetchone()
        
        if existing_user:
            print(f"✅ User already exists: {existing_user[1]} (ID: {existing_user[0]})")
            cursor.close()
            conn.close()
            return True
        
        # Generate user ID and hash password
        user_id = str(uuid.uuid4())
        hashed_password = hash_password(TEST_USER['password'])
        created_at = datetime.utcnow()
        
        # Insert user
        insert_query = """
            INSERT INTO users (
                id, email, hashed_password, full_name, 
                roles, is_active, is_verified, 
                created_at, updated_at
            ) VALUES (
                %s, %s, %s, %s, 
                %s, %s, %s, 
                %s, %s
            )
            RETURNING id, email;
        """
        
        cursor.execute(insert_query, (
            user_id,
            TEST_USER['email'],
            hashed_password,
            TEST_USER['full_name'],
            Json(TEST_USER['roles']),
            TEST_USER['is_active'],
            TEST_USER['is_verified'],
            created_at,
            created_at
        ))
        
        inserted_user = cursor.fetchone()
        conn.commit()
        
        print(f"✅ Test user created successfully!")
        print(f"   ID: {inserted_user[0]}")
        print(f"   Email: {inserted_user[1]}")
        print(f"   Password: {TEST_USER['password']}")
        print(f"   Roles: {', '.join(TEST_USER['roles'])}")
        
        cursor.close()
        conn.close()
        return True
        
    except psycopg2.OperationalError as e:
        print(f"❌ Database connection failed: {e}")
        print(f"\n💡 Troubleshooting:")
        print(f"   1. Check if PostgreSQL container is running:")
        print(f"      docker ps | findstr postgres")
        print(f"   2. Verify port 5432 is exposed:")
        print(f"      netstat -ano | findstr :5432")
        print(f"   3. Check container logs:")
        print(f"      docker logs hccvn-postgres")
        return False
        
    except psycopg2.errors.UndefinedTable as e:
        print(f"❌ Table 'users' does not exist: {e}")
        print(f"\n💡 Solution:")
        print(f"   Run database migrations first:")
        print(f"   docker exec hccvn-auth-service alembic upgrade head")
        return False
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("HCCVN-AI Test User Creation")
    print("=" * 60)
    print()
    
    success = create_test_user()
    
    print()
    if success:
        print("✅ Done! You can now test authentication:")
        print(f"   Email: {TEST_USER['email']}")
        print(f"   Password: {TEST_USER['password']}")
        print()
        print("Test command:")
        print(f'   .\\tools\\test_e2e_api_flow.ps1 -TestEmail "{TEST_USER["email"]}" -TestPassword "{TEST_USER["password"]}"')
        sys.exit(0)
    else:
        print("❌ Failed to create test user")
        sys.exit(1)
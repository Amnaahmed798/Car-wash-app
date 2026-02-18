#!/usr/bin/env python3
"""
Create a test washer account directly in the database.
"""
import os
import psycopg2
from urllib.parse import urlparse

# Read DATABASE_URL from backend/.env
env_path = os.path.join(os.path.dirname(__file__), '.env')
if not os.path.exists(env_path):
    print("ERROR: backend/.env not found")
    exit(1)

with open(env_path) as f:
    for line in f:
        if line.strip() and not line.startswith('#'):
            key, _, value = line.strip().partition('=')
            if key == 'DATABASE_URL':
                DATABASE_URL = value.strip('"').strip("'")
                break
    else:
        print("ERROR: DATABASE_URL not found in .env")
        exit(1)

# Parse connection parameters
parsed = urlparse(DATABASE_URL)
conn_params = {
    'host': parsed.hostname,
    'port': parsed.port or 5432,
    'user': parsed.username,
    'password': parsed.password,
    'dbname': parsed.path.lstrip('/'),
}

# Connect and insert test washer
try:
    conn = psycopg2.connect(**conn_params)
    conn.autocommit = True
    cur = conn.cursor()

    # Check if washer already exists
    cur.execute("SELECT email FROM users WHERE email = 'washer@test.com'")
    if cur.fetchone():
        print("Washer already exists in database")
    else:
        # Insert test washer with hashed password (test123)
        cur.execute("""
            INSERT INTO users (
                id, email, full_name, password_hash, role, status,
                email_verified, phone_number, service_area, created_at, updated_at
            ) VALUES (
                '11111111-1111-1111-1111-111111111111',
                'washer@test.com',
                'Test Washer',
                '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/Lew4BPswSIRdEo9Qm',
                'WASHER',
                'ACTIVE',
                true,
                '1234567890',
                'Riyadh',
                NOW(),
                NOW()
            )
        """)
        print("✓ Created test washer account")
        print("  Email: washer@test.com")
        print("  Password: test123")
        print("  Role: WASHER")
        print("\nNow you can login to the washer dashboard with these credentials!")

    cur.close()
    conn.close()
except Exception as e:
    print(f"ERROR: {str(e)}")
    import traceback
    traceback.print_exc()

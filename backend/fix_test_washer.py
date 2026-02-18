#!/usr/bin/env python3
"""
Fix the test washer status to APPROVED
"""
import os
import psycopg2
from urllib.parse import urlparse

# Read DATABASE_URL from backend/.env
env_path = os.path.join(os.path.dirname(__file__), '.env')
with open(env_path) as f:
    for line in f:
        if line.strip() and not line.startswith('#'):
            key, _, value = line.strip().partition('=')
            if key == 'DATABASE_URL':
                DATABASE_URL = value.strip('"').strip("'")
                break

parsed = urlparse(DATABASE_URL)
conn_params = {
    'host': parsed.hostname,
    'port': parsed.port or 5432,
    'user': parsed.username,
    'password': parsed.password,
    'dbname': parsed.path.lstrip('/'),
}

try:
    conn = psycopg2.connect(**conn_params)
    conn.autocommit = True
    cur = conn.cursor()

    # Update washer status to APPROVED
    cur.execute("""
        UPDATE users
        SET status = 'APPROVED'
        WHERE email = 'washer@test.com' AND role = 'WASHER'
    """)
    if cur.rowcount > 0:
        print("✓ Updated washer status to APPROVED")
    else:
        print("⚠ Washer not found or already APPROVED")

    cur.execute("SELECT email, role, status FROM users WHERE email = 'washer@test.com'")
    result = cur.fetchone()
    if result:
        print(f"\nWasher account:")
        print(f"  Email: {result[0]}")
        print(f"  Role: {result[1]}")
        print(f"  Status: {result[2]}")

    cur.close()
    conn.close()
except Exception as e:
    print(f"ERROR: {str(e)}")

"""
Migration: Add assignment timestamp tracking columns to booking_assignments

Adds: confirmed_at, started_at, completed_at
"""

import os
from dotenv import load_dotenv
import psycopg2
from urllib.parse import urlparse

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL not set")

parsed = urlparse(DATABASE_URL)
conn_params = {
    'host': parsed.hostname,
    'port': parsed.port or 5432,
    'user': parsed.username,
    'password': parsed.password,
    'dbname': parsed.path.lstrip('/'),
}

def migrate():
    conn = None
    try:
        conn = psycopg2.connect(**conn_params)
        conn.autocommit = True
        cur = conn.cursor()

        # Add confirmed_at if not exists
        cur.execute("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'booking_assignments'
            AND column_name = 'confirmed_at'
        """)
        if not cur.fetchone():
            cur.execute("""
                ALTER TABLE booking_assignments
                ADD COLUMN confirmed_at TIMESTAMP WITHOUT TIME ZONE
            """)
            print("✓ Added confirmed_at column")

        # Add started_at if not exists
        cur.execute("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'booking_assignments'
            AND column_name = 'started_at'
        """)
        if not cur.fetchone():
            cur.execute("""
                ALTER TABLE booking_assignments
                ADD COLUMN started_at TIMESTAMP WITHOUT TIME ZONE
            """)
            print("✓ Added started_at column")

        # Add completed_at if not exists
        cur.execute("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'booking_assignments'
            AND column_name = 'completed_at'
        """)
        if not cur.fetchone():
            cur.execute("""
                ALTER TABLE booking_assignments
                ADD COLUMN completed_at TIMESTAMP WITHOUT TIME ZONE
            """)
            print("✓ Added completed_at column")

        print("✓ Migration completed successfully")

    except Exception as e:
        print(f"✗ Migration failed: {str(e)}")
        raise
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    migrate()

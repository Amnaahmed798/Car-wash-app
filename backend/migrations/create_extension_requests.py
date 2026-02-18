"""
Migration: Create extension_requests table

This migration creates the table for storing time extension requests
from washers for bookings.
"""

import os
from dotenv import load_dotenv
import psycopg2
from urllib.parse import urlparse

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL not set in environment")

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

        # Check if table already exists
        cur.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_name = 'extension_requests'
        """)

        if cur.fetchone():
            print("✓ Table extension_requests already exists")
            return

        # Create the table
        cur.execute("""
            CREATE TABLE extension_requests (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                booking_id UUID NOT NULL REFERENCES bookings(id),
                washer_id UUID NOT NULL REFERENCES users(id),
                requested_minutes INTEGER NOT NULL,
                reason TEXT,
                status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
                admin_id UUID REFERENCES users(id),
                admin_notes TEXT,
                requested_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT NOW(),
                resolved_at TIMESTAMP WITHOUT TIME ZONE,
                created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT NOW(),
                updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT NOW()
            )
        """)

        # Create indexes
        cur.execute("""
            CREATE INDEX idx_extension_requests_booking_id ON extension_requests(booking_id)
        """)
        cur.execute("""
            CREATE INDEX idx_extension_requests_washer_id ON extension_requests(washer_id)
        """)
        cur.execute("""
            CREATE INDEX idx_extension_requests_status ON extension_requests(status)
        """)

        print("✓ Migration applied: Created extension_requests table with indexes")

    except Exception as e:
        print(f"✗ Migration failed: {str(e)}")
        raise
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    migrate()

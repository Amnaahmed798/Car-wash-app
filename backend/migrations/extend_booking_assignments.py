"""
Migration: Add extension tracking columns to booking_assignments

Adds: extended_minutes, deadline_extended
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

        # Add extended_minutes if not exists
        cur.execute("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'booking_assignments'
            AND column_name = 'extended_minutes'
        """)
        if not cur.fetchone():
            cur.execute("""
                ALTER TABLE booking_assignments
                ADD COLUMN extended_minutes INTEGER
            """)
            print("✓ Added extended_minutes column")

        # Add deadline_extended if not exists
        cur.execute("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'booking_assignments'
            AND column_name = 'deadline_extended'
        """)
        if not cur.fetchone():
            cur.execute("""
                ALTER TABLE booking_assignments
                ADD COLUMN deadline_extended TIMESTAMP WITHOUT TIME ZONE
            """)
            print("✓ Added deadline_extended column")

        print("✓ Migration completed successfully")

    except Exception as e:
        print(f"✗ Migration failed: {str(e)}")
        raise
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    migrate()

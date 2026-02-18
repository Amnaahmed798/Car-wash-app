"""
Migration: Add estimated_duration_minutes to booking_assignments table
"""

import os
from dotenv import load_dotenv
import psycopg2
from urllib.parse import urlparse

# Load environment variables
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL not set in environment")

# Parse the connection URL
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

        # Check if column exists
        cur.execute("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'booking_assignments'
            AND column_name = 'estimated_duration_minutes'
        """)

        if cur.fetchone():
            print("✓ Column estimated_duration_minutes already exists")
            return

        # Add column
        cur.execute("""
            ALTER TABLE booking_assignments
            ADD COLUMN estimated_duration_minutes INTEGER
        """)
        print("✓ Migration applied: Added estimated_duration_minutes column")

    except Exception as e:
        print(f"✗ Migration failed: {str(e)}")
        raise
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    migrate()

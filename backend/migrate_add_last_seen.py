"""
Migration: Add last_seen column to users table
"""
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlmodel import create_engine, text

# Use same database URL as the app
DATABASE_URL = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

engine = create_engine(DATABASE_URL)

def migrate():
    with engine.connect() as conn:
        # Check if column already exists
        result = conn.execute(text("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name='users' AND column_name='last_seen'
        """))
        if result.fetchone():
            print("Column 'last_seen' already exists in users table. Skipping.")
            return

        # Add the column
        print("Adding 'last_seen' column to users table...")
        conn.execute(text("""
            ALTER TABLE users
            ADD COLUMN last_seen TIMESTAMP
        """))
        conn.commit()
        print("✓ Migration completed: last_seen column added")

if __name__ == "__main__":
    migrate()

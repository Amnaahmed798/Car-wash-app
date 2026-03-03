"""
Migration: Add is_online column to users table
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
            WHERE table_name='users' AND column_name='is_online'
        """))
        if result.fetchone():
            print("Column 'is_online' already exists in users table. Skipping.")
            return

        # Add the column
        print("Adding 'is_online' column to users table...")
        conn.execute(text("""
            ALTER TABLE users
            ADD COLUMN is_online BOOLEAN DEFAULT FALSE NOT NULL
        """))
        conn.commit()
        print("✓ Migration completed: is_online column added with default FALSE")

if __name__ == "__main__":
    migrate()

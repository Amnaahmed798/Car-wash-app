#!/usr/bin/env python3
"""
Script to add the missing columns to the services table.
"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Load environment variables
load_dotenv()

# Get database URL
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://username:password@ep-xxx-neon-project-123456.us-east-1.aws.neon.tech/dbname?sslmode=require")

# Replace with your actual database connection string
if "ep-xxx-neon-project" in DATABASE_URL:
    print("ERROR: Please configure your actual DATABASE_URL in the .env file")
    exit(1)

# Create engine
engine = create_engine(DATABASE_URL)

def add_missing_columns():
    """Add all missing columns to the services table."""
    with engine.connect() as conn:
        # Check and add parent_service_id column
        result = conn.execute(text("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'services' AND column_name = 'parent_service_id'
        """))

        if not result.fetchone():
            print("Adding 'parent_service_id' column to services table...")
            conn.execute(text("ALTER TABLE services ADD COLUMN parent_service_id INTEGER"))
            print("Column 'parent_service_id' added successfully")
        else:
            print("Column 'parent_service_id' already exists in services table")

        # Check and add service_type column
        result = conn.execute(text("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'services' AND column_name = 'service_type'
        """))

        if not result.fetchone():
            print("Adding 'service_type' column to services table...")
            conn.execute(text("ALTER TABLE services ADD COLUMN service_type VARCHAR(50) DEFAULT 'sub_service'"))
            print("Column 'service_type' added successfully")
        else:
            print("Column 'service_type' already exists in services table")

        # Check and add detailed_description column
        result = conn.execute(text("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'services' AND column_name = 'detailed_description'
        """))

        if not result.fetchone():
            print("Adding 'detailed_description' column to services table...")
            conn.execute(text("ALTER TABLE services ADD COLUMN detailed_description TEXT"))
            print("Column 'detailed_description' added successfully")
        else:
            print("Column 'detailed_description' already exists in services table")

        # Check and add image_path column
        result = conn.execute(text("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'services' AND column_name = 'image_path'
        """))

        if not result.fetchone():
            print("Adding 'image_path' column to services table...")
            conn.execute(text("ALTER TABLE services ADD COLUMN image_path VARCHAR(500)"))
            print("Column 'image_path' added successfully")
        else:
            print("Column 'image_path' already exists in services table")

        # Check and add sort_order column
        result = conn.execute(text("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'services' AND column_name = 'sort_order'
        """))

        if not result.fetchone():
            print("Adding 'sort_order' column to services table...")
            conn.execute(text("ALTER TABLE services ADD COLUMN sort_order INTEGER DEFAULT 0"))
            print("Column 'sort_order' added successfully")
        else:
            print("Column 'sort_order' already exists in services table")

        # Commit all changes
        conn.commit()
        print("All missing columns added successfully!")

if __name__ == "__main__":
    add_missing_columns()
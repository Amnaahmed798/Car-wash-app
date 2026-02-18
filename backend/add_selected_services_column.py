#!/usr/bin/env python3
"""
Script to add the missing selected_services column to the bookings table
"""

import os
from sqlmodel import create_engine, Session
from sqlalchemy import text

def add_selected_services_column():
    """Add the selected_services column to the bookings table if it doesn't exist"""

    # Get database URL from environment or use default
    database_url = os.getenv("DATABASE_URL", os.getenv("NEON_DATABASE_URL", "postgresql://localhost:5432/car_wash_db"))

    print(f"Connecting to database: {database_url}")

    engine = create_engine(database_url)

    with Session(engine) as session:
        # Check if the column already exists
        check_column_query = text("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'bookings' AND column_name = 'selected_services'
        """)

        result = session.exec(check_column_query)
        column_exists = result.first() is not None

        if column_exists:
            print("selected_services column already exists in bookings table")
            return

        # Add the selected_services column as JSONB type
        alter_table_query = text("""
            ALTER TABLE bookings
            ADD COLUMN selected_services JSONB DEFAULT '[]'::jsonb
        """)

        try:
            session.exec(alter_table_query)
            session.commit()
            print("Successfully added selected_services column to bookings table")
            print("Column added with JSONB type and default value of empty array")
        except Exception as e:
            print(f"Error adding column: {e}")
            session.rollback()
            raise

if __name__ == "__main__":
    print("Adding selected_services column to bookings table...")
    add_selected_services_column()
    print("Migration completed successfully!")
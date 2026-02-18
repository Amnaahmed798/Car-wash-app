#!/usr/bin/env python3
"""
Migration script to add the location column to the bookings table
"""

import os
from sqlmodel import create_engine, Session
from sqlalchemy import text
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def add_location_to_bookings():
    """Add the location column to the bookings table if it doesn't exist"""

    # Get database URL from environment
    database_url = os.getenv("DATABASE_URL", os.getenv("NEON_DATABASE_URL"))

    if not database_url:
        print("Error: DATABASE_URL or NEON_DATABASE_URL environment variable not set")
        print("Please set the database URL in your .env file")
        return False

    print(f"Connecting to database: {database_url.replace('@', '***@')[:50]}...")

    try:
        engine = create_engine(database_url)

        with Session(engine) as session:
            # Check if the location column already exists
            check_location_column_query = text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'bookings' AND column_name = 'location'
            """)

            result = session.exec(check_location_column_query)
            location_column_exists = result.first() is not None

            if location_column_exists:
                print("✓ location column already exists in bookings table")
            else:
                # Add the location column as VARCHAR type
                alter_table_add_location_query = text("""
                    ALTER TABLE bookings
                    ADD COLUMN location VARCHAR(255) DEFAULT NULL
                """)

                print("Adding location column to bookings table...")
                session.exec(alter_table_add_location_query)
                session.commit()
                print("✓ Successfully added location column to bookings table")

            # Also ensure selected_services column exists
            check_services_column_query = text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'bookings' AND column_name = 'selected_services'
            """)

            result = session.exec(check_services_column_query)
            services_column_exists = result.first() is not None

            if services_column_exists:
                print("✓ selected_services column already exists in bookings table")
            else:
                # Add the selected_services column as JSONB type
                alter_table_add_services_query = text("""
                    ALTER TABLE bookings
                    ADD COLUMN selected_services JSONB DEFAULT '[]'::jsonb
                """)

                print("Adding selected_services column to bookings table...")
                session.exec(alter_table_add_services_query)
                session.commit()
                print("✓ Successfully added selected_services column to bookings table")

            return True

    except Exception as e:
        print(f"✗ Error migrating bookings table: {e}")
        print("\nThis error might occur because:")
        print("- The database server is not accessible")
        print("- Invalid database credentials in your .env file")
        print("- The database doesn't exist yet")

        # Try to provide some guidance
        print("\nTo fix this:")
        print("1. Make sure your PostgreSQL server is running")
        print("2. Check your .env file has correct DATABASE_URL or NEON_DATABASE_URL")
        print("3. Ensure the database exists and the credentials are correct")
        return False

if __name__ == "__main__":
    print("Starting bookings table migration for location and services...")
    success = add_location_to_bookings()

    if success:
        print("\n🎉 Migration completed successfully!")
        print("Location and selected_services columns are now available in bookings table.")
    else:
        print("\n❌ Migration failed!")
        print("Please check your database configuration and try again.")
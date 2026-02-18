#!/usr/bin/env python3
"""
Migration script to add the missing selected_services column to the bookings table
"""

import os
from sqlmodel import create_engine, Session
from sqlalchemy import text
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def migrate_bookings_table():
    """Add the selected_services column to the bookings table if it doesn't exist"""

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
            # Check if the column already exists
            check_column_query = text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'bookings' AND column_name = 'selected_services'
            """)

            result = session.exec(check_column_query)
            column_exists = result.first() is not None

            if column_exists:
                print("✓ selected_services column already exists in bookings table")
                return True

            # Add the selected_services column as JSONB type
            alter_table_query = text("""
                ALTER TABLE bookings
                ADD COLUMN selected_services JSONB DEFAULT '[]'::jsonb
            """)

            print("Adding selected_services column to bookings table...")
            session.exec(alter_table_query)
            session.commit()
            print("✓ Successfully added selected_services column to bookings table")
            print("✓ Column added with JSONB type and default value of empty array")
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
    print("Starting bookings table migration...")
    success = migrate_bookings_table()

    if success:
        print("\n🎉 Migration completed successfully!")
        print("You should now be able to create bookings with selected services.")
    else:
        print("\n❌ Migration failed!")
        print("Please check your database configuration and try again.")
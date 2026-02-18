#!/usr/bin/env python3
"""
Script to clear all bookings from the database
"""

import os
from sqlmodel import create_engine, Session, select, SQLModel
from dotenv import load_dotenv
from sqlalchemy import MetaData, Table

# Load environment variables
load_dotenv()

def clear_all_bookings():
    """Clear all booking records from the database"""

    # Get database URL from environment
    database_url = os.getenv("DATABASE_URL", os.getenv("NEON_DATABASE_URL"))

    if not database_url:
        print("Error: DATABASE_URL or NEON_DATABASE_URL environment variable not set")
        print("Please set the database URL in your .env file")
        return False

    print(f"Connecting to database: {database_url.replace('@', '***@')[:50]}...")

    try:
        engine = create_engine(database_url)

        # Use raw SQL to delete from the bookings table
        from sqlalchemy import text

        with Session(engine) as session:
            # Count existing bookings
            result = session.exec(text("SELECT COUNT(*) FROM bookings")).first()
            booking_count = result[0] if result else 0

            print(f"Found {booking_count} bookings to delete...")

            if booking_count == 0:
                print("No bookings found in the database.")
                return True

            # First delete related booking assignments to avoid foreign key constraint
            session.exec(text("DELETE FROM booking_assignments"))

            # Then delete all bookings
            session.exec(text("DELETE FROM bookings"))
            session.commit()

            print(f"Successfully deleted {booking_count} bookings from the database.")

            # Verify deletion
            result_after = session.exec(text("SELECT COUNT(*) FROM bookings")).first()
            remaining_count = result_after[0] if result_after else 0
            print(f"Remaining bookings after deletion: {remaining_count}")

            return True

    except Exception as e:
        print(f"✗ Error clearing bookings: {e}")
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
    print("Starting to clear all bookings...")
    success = clear_all_bookings()

    if success:
        print("\n🎉 All bookings cleared successfully!")
        print("You can now start fresh with a clean database.")
    else:
        print("\n❌ Failed to clear bookings!")
        print("Please check your database configuration and try again.")
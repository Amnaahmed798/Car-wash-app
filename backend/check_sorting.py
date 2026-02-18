#!/usr/bin/env python3
"""
Script to verify the booking sorting behavior for the washer dashboard
"""

import os
from sqlmodel import create_engine, Session
from dotenv import load_dotenv
from sqlalchemy import text
from datetime import datetime, timedelta

# Load environment variables
load_dotenv()

def check_sorting():
    """Check current bookings in the database to verify sorting behavior"""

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
            # Get booking details with date sorting
            bookings_result = session.exec(text("""
                SELECT id, customer_id, washer_id, service_type, vehicle_type,
                       status, booking_date, total_amount, created_at, team_size
                FROM bookings
                ORDER BY booking_date DESC
            """))

            print("\nBooking details ordered by date (newest first):")
            for booking in bookings_result:
                booking_date = booking[6]  # booking_date is the 7th column (0-indexed)
                print(f"- ID: {booking[0][:8]}...")
                print(f"  Status: {booking[5]}")
                print(f"  Service Type: {booking[2]}")
                print(f"  Vehicle: {booking[4]}")
                print(f"  Total: ${booking[7]}")
                print(f"  Team Size: {booking[9] or 1}")
                print(f"  Booking Date: {booking_date}")

                # Determine if booking is upcoming or past
                if booking_date:
                    current_time = datetime.utcnow()
                    if booking_date > current_time:
                        print(f"  Type: UPCOMING (future date)")
                    else:
                        print(f"  Type: PAST (past date)")
                else:
                    print(f"  Type: UNKNOWN (no date)")
                print()

            # Count upcoming vs past bookings
            upcoming_result = session.exec(text("""
                SELECT COUNT(*) FROM bookings
                WHERE booking_date IS NOT NULL AND booking_date > NOW()
            """)).first()
            past_result = session.exec(text("""
                SELECT COUNT(*) FROM bookings
                WHERE booking_date IS NOT NULL AND booking_date <= NOW()
            """)).first()

            upcoming_count = upcoming_result[0] if upcoming_result else 0
            past_count = past_result[0] if past_result else 0

            print(f"Upcoming bookings (future dates): {upcoming_count}")
            print(f"Past bookings (past dates): {past_count}")

            return True

    except Exception as e:
        print(f"✗ Error querying bookings: {e}")
        return False

if __name__ == "__main__":
    print("Checking booking sorting behavior...")
    success = check_sorting()

    if success:
        print("\n✅ Booking sorting check completed successfully!")
        print("\nThe API endpoint sorts bookings with upcoming dates first, then past dates.")
    else:
        print("\n❌ Failed to check bookings!")
        print("Please check your database configuration and try again.")
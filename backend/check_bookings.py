#!/usr/bin/env python3
"""
Script to check current bookings in the database (fixed version)
"""

import os
from sqlmodel import create_engine, Session, select
from dotenv import load_dotenv
from sqlalchemy import text

# Load environment variables
load_dotenv()

def check_bookings():
    """Check current bookings in the database using raw SQL"""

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
            # Count existing bookings using raw SQL
            result = session.exec(text("SELECT COUNT(*) FROM bookings")).first()
            booking_count = result[0] if result else 0

            print(f'Found {booking_count} booking(s) in the database.')

            if booking_count > 0:
                # Get booking details
                bookings_result = session.exec(text("""
                    SELECT id, customer_id, washer_id, service_type, vehicle_type,
                           status, booking_date, total_amount, created_at, team_size
                    FROM bookings
                    ORDER BY created_at DESC
                """))

                print("\nBooking details:")
                for booking in bookings_result:
                    print(f"- ID: {booking[0]}")
                    print(f"  Status: {booking[5]}")
                    print(f"  Service Type: {booking[2]}")  # Note: service_type seems to be storing a UUID
                    print(f"  Vehicle: {booking[4]}")
                    print(f"  Total: ${booking[7]}")
                    print(f"  Team Size: {booking[9] or 1}")
                    print(f"  Created At: {booking[8]}")

                    # Check if this booking has any assignments
                    assignment_query = text("""
                        SELECT COUNT(*)
                        FROM booking_assignments
                        WHERE booking_id = :booking_id
                    """)
                    assignment_params = {"booking_id": str(booking[0])}
                    assignment_result = session.exec(assignment_query, assignment_params).first()

                    assignment_count = assignment_result[0] if assignment_result else 0
                    print(f"  Assignments: {assignment_count}")

                    if assignment_count > 0:
                        # Get washer IDs assigned to this booking
                        washer_query = text("""
                            SELECT ba.washer_id, u.full_name, u.email
                            FROM booking_assignments ba
                            LEFT JOIN users u ON ba.washer_id = u.id
                            WHERE ba.booking_id = :booking_id
                        """)
                        washer_params = {"booking_id": str(booking[0])}
                        washer_results = session.exec(washer_query, washer_params)

                        for washer in washer_results:
                            print(f"    - Washer: {washer[1]} ({washer[2]})")

                    print()
            else:
                print("No bookings found in the database.")

            # Also check for any pending bookings
            pending_result = session.exec(text("SELECT COUNT(*) FROM bookings WHERE status = 'PENDING'")).first()
            pending_count = pending_result[0] if pending_result else 0
            print(f"Pending bookings (available for washers): {pending_count}")

            return True

    except Exception as e:
        print(f"✗ Error querying bookings: {e}")
        return False

if __name__ == "__main__":
    print("Checking current bookings in the database...")
    success = check_bookings()

    if success:
        print("\n✅ Booking check completed successfully!")
        print("\nNote: Washers only see 'PENDING' bookings in their 'Available Jobs' section.")
        print("Bookings with 'ACCEPTED', 'IN_PROGRESS', or 'COMPLETED' status won't appear in 'Available Jobs'.")
    else:
        print("\n❌ Failed to check bookings!")
        print("Please check your database configuration and try again.")
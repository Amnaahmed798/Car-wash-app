"""
Script to clear all manual location data (latitude/longitude) from washers and bookings.
After running this, locations will only be determined through GPS tracking.
"""

import os
import sys
from sqlalchemy import create_engine, text

def clear_manual_locations():
    # Get database URL from environment
    database_url = os.getenv(
        "DATABASE_URL",
        "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
    )

    # Create engine
    engine = create_engine(database_url)

    with engine.connect() as conn:
        # Clear latitude/longitude from all washers (users with role WASHER)
        print("Clearing location data from washers...")
        washer_result = conn.execute(text("""
            UPDATE users
            SET latitude = NULL, longitude = NULL
            WHERE role = 'WASHER'
            RETURNING id, full_name
        """))
        cleared_washers = washer_result.fetchall()
        print(f"✓ Cleared locations for {len(cleared_washers)} washers")
        for washer in cleared_washers[:5]:
            print(f"  - {washer.full_name} (ID: {washer.id})")
        if len(cleared_washers) > 5:
            print(f"  ... and {len(cleared_washers) - 5} more")

        # Clear latitude/longitude from all bookings
        print("\nClearing location data from bookings...")
        booking_result = conn.execute(text("""
            UPDATE bookings
            SET latitude = NULL, longitude = NULL
            WHERE latitude IS NOT NULL OR longitude IS NOT NULL
            RETURNING id, location
        """))
        cleared_bookings = booking_result.fetchall()
        print(f"✓ Cleared coordinates from {len(cleared_bookings)} bookings")
        for booking in cleared_bookings[:5]:
            print(f"  - Booking {booking.id}: {booking.location}")
        if len(cleared_bookings) > 5:
            print(f"  ... and {len(cleared_bookings) - 5} more")

        conn.commit()
        print("\n✅ All manual location data has been cleared!")
        print("Locations will now be determined solely through GPS tracking.")

if __name__ == "__main__":
    clear_manual_locations()

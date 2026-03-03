"""
Script to clear all manual location data (latitude/longitude) from washers and bookings.
After running this, locations will only be determined through GPS tracking.
"""

import sys
from sqlmodel import Session, select
from src.database import Database
from src.models.auth_models import User, Booking, UserRole

def clear_manual_locations():
    db = Database()

    with db.engine.connect() as conn:
        # Clear latitude/longitude from all washers
        print("Clearing location data from washers...")
        washer_update = """
        UPDATE users
        SET latitude = NULL, longitude = NULL
        WHERE role = 'WASHER'
        RETURNING id, full_name
        """
        result = conn.execute(washer_update)
        cleared_washers = result.fetchall()
        print(f"✓ Cleared locations for {len(cleared_washers)} washers")
        for washer in cleared_washers[:5]:  # Show first 5
            print(f"  - {washer.full_name} (ID: {washer.id})")
        if len(cleared_washers) > 5:
            print(f"  ... and {len(cleared_washers) - 5} more")

        # Clear latitude/longitude from all bookings (if they exist)
        print("\nClearing location data from bookings...")
        booking_update = """
        UPDATE booking
        SET latitude = NULL, longitude = NULL
        WHERE latitude IS NOT NULL OR longitude IS NOT NULL
        RETURNING id, location
        """
        result = conn.execute(booking_update)
        cleared_bookings = result.fetchall()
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

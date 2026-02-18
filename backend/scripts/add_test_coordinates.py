#!/usr/bin/env python3
"""
Script to add test coordinates for existing washers and bookings.
This manual override gives specific lat/lng to test the map feature.
"""

import sys
from pathlib import Path

# Add backend directory to path so we can import from src
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from sqlmodel import Session, select
from src.database import engine
from src.models.auth_models import User, Booking, UserRole
import uuid

def add_test_coordinates():
    """Add known coordinates to existing washers and bookings for testing"""

    # Test data: manually assign coordinates to existing records
    with Session(engine) as session:
        # Find washers without coordinates and assign test coordinates (Riyadh area)
        washers = session.exec(
            select(User).where(
                User.role == UserRole.WASHER,
                (User.latitude.is_(None) | User.longitude.is_(None))
            )
        ).all()

        test_coordinates = [
            (24.7136, 46.6753),   # Riyadh city center
            (24.7236, 46.6853),   # Near Riyadh
            (24.7336, 46.6653),   # Near Riyadh
        ]

        for i, washer in enumerate(washers[:3]):  # Update first 3 washers
            lat, lng = test_coordinates[i % len(test_coordinates)]
            washer.latitude = lat
            washer.longitude = lng
            session.add(washer)
            print(f"✓ Updated washer {washer.full_name} with coordinates ({lat}, {lng})")

        # Find bookings without coordinates and assign test coordinates
        bookings = session.exec(
            select(Booking).where(
                (Booking.latitude.is_(None) | Booking.longitude.is_(None))
            )
        ).all()

        booking_coords = [
            (24.7136, 46.6753),   # Same as washer 1
            (24.7036, 46.6853),   # Different location
            (24.7236, 46.6653),   # Different location
        ]

        for i, booking in enumerate(bookings[:3]):  # Update first 3 bookings
            lat, lng = booking_coords[i % len(booking_coords)]
            booking.latitude = lat
            booking.longitude = lng
            session.add(booking)
            print(f"✓ Updated booking {booking.id} with coordinates ({lat}, {lng})")

        session.commit()

        # Verify
        washers_with_coords = session.exec(
            select(User).where(
                User.role == UserRole.WASHER,
                User.latitude.is_not(None),
                User.longitude.is_not(None)
            )
        ).all()
        bookings_with_coords = session.exec(
            select(Booking).where(
                Booking.latitude.is_not(None),
                Booking.longitude.is_not(None)
            )
        ).all()

        print(f"\n✓ Coordinate setup complete!")
        print(f"  Washers with coordinates: {len(washers_with_coords)}")
        print(f"  Bookings with coordinates: {len(bookings_with_coords)}")


if __name__ == "__main__":
    try:
        add_test_coordinates()
        print("\n✓ Test coordinates added successfully. You can now test the map feature.")
    except Exception as e:
        print(f"✗ Error: {str(e)}", file=sys.stderr)
        sys.exit(1)

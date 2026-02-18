"""
Create a conflicting booking for aliza to test availability status
"""
import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import User, Booking, BookingStatus, UserRole
from datetime import datetime, timedelta, timezone

# Get the Madinah booking we've been testing
BOOKING_ID = "e1137af0-b26a-417d-a45e-f6a710232a7b"

with Session(engine) as session:
    # Get the booking
    booking = session.exec(select(Booking).where(Booking.id == BOOKING_ID)).first()
    if not booking:
        print(f"Booking {BOOKING_ID} not found!")
        exit(1)

    print(f"Test booking: {booking.location}")
    print(f"Booking time: {booking.booking_date}")
    print(f"Customer: {booking.customer.full_name if booking.customer else 'Unknown'}")

    # Get aliza
    aliza = session.exec(select(User).where(User.full_name == "aliza")).first()
    if not aliza:
        print("Washer 'aliza' not found!")
        exit(1)

    print(f"\nCreating conflicting booking for aliza...")

    # Create a booking that conflicts: from 8:00 AM to 12:00 PM on the same day
    # The test Madinah booking is at 10:00 AM on 2025-06-15
    conflicting_date = booking.booking_date.replace(hour=8, minute=0, second=0, microsecond=0)

    conflicting_booking = Booking(
        customer_id=booking.customer_id,
        service_type="Waterless Wash",
        vehicle_type="sedan",
        vehicle_model="Toyota Camry",
        vehicle_color="White",
        team_size=1,
        booking_date=conflicting_date,
        location=booking.location,
        latitude=booking.latitude,
        longitude=booking.longitude,
        status=BookingStatus.ASSIGNED,
        washer_id=aliza.id,
        notes="Test conflicting booking for aliza - assigned from 8 AM to 12 PM"
    )

    session.add(conflicting_booking)
    session.commit()
    session.refresh(conflicting_booking)

    print(f"✓ Created conflicting booking: ID={conflicting_booking.id}")
    print(f"  Time: {conflicting_booking.booking_date} (4 hours)")
    print(f"  Washer: {aliza.full_name}")
    print(f"  Status: {conflicting_booking.status}")
    print(f"\nNow when admin fetches suggested washers, aliza should show:")
    print(f"  - is_available: false")
    print(f"  - availability_note: 'Busy until 12:15 PM' or similar")
    print(f"\nAnd she should be sorted AFTER any available washers (like amna or amnaahmed if they're free)")

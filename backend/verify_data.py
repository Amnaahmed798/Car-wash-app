import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import User, Booking, BookingStatus
from datetime import datetime

with Session(engine) as session:
    # Get all washers
    washers = session.exec(select(User).where(User.role == UserRole.WASHER)).all()
    print(f"Total washers: {len(washers)}\n")

    for w in washers:
        print(f"Washer: {w.full_name} ({w.service_area})")
        bookings = session.exec(
            select(Booking).where(
                Booking.washer_id == w.id,
                Booking.status.in_([
                    BookingStatus.ASSIGNED,
                    BookingStatus.ACCEPTED,
                    BookingStatus.ON_THE_WAY,
                    BookingStatus.IN_PROGRESS,
                    BookingStatus.TEAM_FORMED
                ])
            )
        ).all()
        if bookings:
            print(f"  Upcoming bookings:")
            for b in bookings:
                print(f"    - {b.booking_date.strftime('%Y-%m-%d %I:%M %p')} | {b.status} | {b.location[:40]}")
        else:
            print(f"  No upcoming bookings - should be AVAILABLE")
        print()

    # Find the Madinah test booking
    print("="*80)
    print("MADINAH TEST BOOKING:")
    main_booking = session.exec(select(Booking).where(Booking.id == "e1137af0-b26a-417d-a45e-f6a710232a7b")).first()
    if main_booking:
        print(f"Time: {main_booking.booking_date}")
        print(f"Location: {main_booking.location}")

import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import User, Booking, BookingStatus
from datetime import datetime

with Session(engine) as session:
    # Get aliza
    aliza = session.exec(select(User).where(User.full_name == "aliza")).first()
    if not aliza:
        print("Aliza not found!")
        exit(1)

    print(f"Washer: {aliza.full_name} (ID: {aliza.id})")
    print(f"Service Area: {aliza.service_area}")
    print(f"Coordinates: ({aliza.latitude}, {aliza.longitude})")
    print("\n" + "="*80)

    # Get all of aliza's bookings with relevant statuses
    bookings = session.exec(
        select(Booking).where(
            Booking.washer_id == aliza.id,
            Booking.status.in_([
                BookingStatus.ASSIGNED,
                BookingStatus.ACCEPTED,
                BookingStatus.ON_THE_WAY,
                BookingStatus.IN_PROGRESS,
                BookingStatus.TEAM_FORMED
            ])
        ).order_by(Booking.booking_date)
    ).all()

    print(f"Aliza's upcoming bookings: {len(bookings)}")
    print("="*80)

    if bookings:
        print(f"{'Date & Time':<30} {'Status':<15} {'Location':<40}")
        print("-"*100)
        for b in bookings:
            print(f"{b.booking_date.strftime('%Y-%m-%d %I:%M %p'):<30} {b.status:<15} {b.location[:40]}")
    else:
        print("No upcoming bookings - aliza should be AVAILABLE")

    print("\n" + "="*80)
    print("All bookings (any status):")
    all_bookings = session.exec(select(Booking).where(Booking.washer_id == aliza.id).order_by(Booking.booking_date)).all()
    for b in all_bookings:
        print(f"{b.booking_date.strftime('%Y-%m-%d %I:%M %p')} | {b.status} | {b.location[:50]}")

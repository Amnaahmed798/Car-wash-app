import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import Booking, BookingStatus
from datetime import datetime

with Session(engine) as session:
    # Find all bookings that are in the past but not completed/cancelled
    now = datetime.now()
    past_bookings = session.exec(
        select(Booking).where(
            Booking.booking_date < now,
            Booking.status.in_([
                BookingStatus.ASSIGNED,
                BookingStatus.ACCEPTED,
                BookingStatus.TEAM_FORMED,
                BookingStatus.ON_THE_WAY,
                BookingStatus.IN_PROGRESS
            ])
        )
    ).all()
    
    print(f"Found {len(past_bookings)} past bookings that need completion:")
    for b in past_bookings:
        print(f"  ID: {str(b.id)[:20]}... | Time: {b.booking_date} | Status: {b.status}")
    
    # Update them all to COMPLETED
    for b in past_bookings:
        b.status = BookingStatus.COMPLETED
        b.completed_at = now
        session.add(b)
    
    session.commit()
    print(f"\n✓ Updated {len(past_bookings)} bookings to COMPLETED")

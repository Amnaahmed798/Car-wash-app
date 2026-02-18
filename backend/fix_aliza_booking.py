import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import User, Booking, BookingStatus
from datetime import datetime

with Session(engine) as session:
    # Find aliza's 8:00 AM booking
    booking = session.exec(
        select(Booking).where(
            Booking.washer_id == "7d083112-3884-4261-8b69-4fa53eaa1e9a",
            Booking.booking_date >= datetime(2025, 6, 12, 0, 0, 0),
            Booking.booking_date < datetime(2025, 6, 13, 0, 0, 0)
        )
    ).first()
    
    if booking:
        print(f"Booking ID: {booking.id}")
        print(f"Current status: {booking.status}")
        print(f"Time: {booking.booking_date}")
        print(f"Location: {booking.location}")
        
        # Check if booking time has passed
        if booking.booking_date < datetime.now():
            print("\n✓ The booking time has PASSED. Updating to COMPLETED...")
            booking.status = BookingStatus.COMPLETED
            booking.completed_at = datetime.now()
            session.commit()
            print("✓ Booking marked as COMPLETED")
        else:
            print("\n✗ Booking time has NOT passed yet")
    else:
        print("No booking found for aliza")

import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import User, Booking, BookingStatus
from datetime import datetime

with Session(engine) as session:
    # Get all bookings with their washers
    bookings = session.exec(
        select(Booking).order_by(Booking.booking_date.desc())
    ).all()
    
    print(f"Total bookings: {len(bookings)}\n")
    print("="*120)
    print(f"{'ID':<20} {'Time':<20} {'Status':<15} {'Washer':<15} {'Location'}")
    print("-"*120)
    
    for b in bookings:
        washer = session.exec(select(User).where(User.id == b.washer_id)).first() if b.washer_id else None
        washer_name = washer.full_name if washer else "Unassigned"
        time_str = b.booking_date.strftime('%Y-%m-%d %I:%M %p')
        is_past = b.booking_date < datetime.now()
        marker = "✓" if is_past else "▶"
        print(f"{str(b.id)[:18]:<20} {time_str:<20} {b.status:<15} {washer_name:<15} {b.location[:40]}")

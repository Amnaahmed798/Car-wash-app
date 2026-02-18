import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neodb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import User, Booking, BookingStatus, UserRole
from datetime import datetime

with Session(engine) as session:
    # Check all washers with coordinates
    washers = session.exec(select(User).where(User.role == UserRole.WASHER)).all()
    print("WASHERS:")
    print(f"{'Name':<12} {'City':<12} {'Lat':<12} {'Lon':<12}")
    print("-"*60)
    for w in washers:
        print(f"{w.full_name:<12} {w.service_area:<12} {w.latitude:<12} {w.longitude:<12}")
    
    print("\n" + "="*80)
    
    # Check aliza's bookings
    aliza = session.exec(select(User).where(User.full_name == "aliza")).first()
    if aliza:
        print(f"\nALIZA'S BOOKINGS:")
        bookings = session.exec(select(Booking).where(Booking.washer_id == aliza.id).order_by(Booking.booking_date)).all()
        now = datetime.now()
        print(f"Current time: {now}")
        print("-"*80)
        for b in bookings:
            is_past = b.booking_date < now
            duration = now - b.booking_date if is_past else b.booking_date - now
            print(f"ID: {str(b.id)[:20]}...")
            print(f"  Time: {b.booking_date}")
            print(f"  Status: {b.status}")
            print(f"  Location: {b.location[:50] if b.location else 'No location'}")
            print(f"  Past? {is_past}")
            print()

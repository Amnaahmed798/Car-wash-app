import os
from dotenv import load_dotenv
load_dotenv()

from sqlmodel import create_engine, Session, select
from src.models.auth_models import User, Booking, BookingStatus, UserRole
from datetime import datetime

database_url = os.getenv("DATABASE_URL")
if not database_url:
    print("ERROR: DATABASE_URL not set")
    exit(1)

engine = create_engine(database_url)

with Session(engine) as session:
    # Check washers
    washers = session.exec(select(User).where(User.role == UserRole.WASHER)).all()
    print(f"WASHERS (total: {len(washers)}):")
    print(f"{'Name':<12} {'City':<12} {'Lat':<12} {'Lon':<12}")
    print("-"*60)
    for w in washers:
        has_coords = w.latitude and w.longitude
        print(f"{w.full_name:<12} {str(w.service_area)[:12]:<12} {str(w.latitude)[:12]:<12} {str(w.longitude)[:12]:<12} {'✓' if has_coords else '✗ NO COORDS'}")
    
    print("\n" + "="*80)
    
    # Check aliza's bookings with status
    aliza = session.exec(select(User).where(User.full_name == "aliza")).first()
    if aliza:
        print(f"\nALIZA'S BOOKINGS:")
        bookings = session.exec(select(Booking).where(Booking.washer_id == aliza.id).order_by(Booking.booking_date)).all()
        now = datetime.now()
        print(f"Current time: {now}")
        print("-"*80)
        for b in bookings:
            is_past = b.booking_date < now
            print(f"ID: {str(b.id)[:20]}...")
            print(f"  Time: {b.booking_date}")
            print(f"  Status: {b.status}")
            print(f"  Location: {b.location[:50] if b.location else 'No location'}")
            print(f"  Past booking? {is_past}")
            if is_past and b.status not in ['COMPLETED', 'CANCELLED']:
                print(f"  >>> SHOULD BE COMPLETED BUT IS '{b.status}'!")
            print()

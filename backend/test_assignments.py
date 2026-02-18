#!/usr/bin/env python3
import sys
import os

os.chdir('/home/misbah/projects/car_wash/backend')
sys.path.insert(0, 'src')

# Import after path setup
import uuid
sys.path.insert(0, 'src')
from sqlmodel import create_engine, Session, select
from models.booking_models import Booking, BookingAssignment
from models.auth_models import User

# Database connection
DATABASE_URL = "postgresql+psycopg2://carwash:carwash123@localhost:5432/carwash_db"
engine = create_engine(DATABASE_URL)

booking_id = uuid.UUID('a574c218-b9cb-4c19-8b29-ccc142a38919')

with Session(engine) as session:
    # Get booking
    booking = session.get(Booking, booking_id)
    if not booking:
        print("ERROR: Booking not found!")
        sys.exit(1)

    print(f"Booking: {booking.id}")
    print(f"Status: {booking.status}, team_size: {booking.team_size}")

    # Get assignments
    assignments = session.exec(
        select(BookingAssignment).where(BookingAssignment.booking_id == booking_id)
    ).all()

    print(f"\nFound {len(assignments)} assignments:")
    for a in assignments:
        print(f"  - Assignment ID: {a.id}")
        print(f"    Washer ID: {a.washer_id}")
        print(f"    Status: {a.status}")
        print(f"    Assigned at: {a.assigned_at}")

        # Get user
        user = session.get(User, a.washer_id)
        if user:
            print(f"    User found: {user.full_name}, service_area: {user.service_area}")
        else:
            print(f"    User NOT FOUND!")

    # Now simulate what the API does
    assigned_washer_ids = [str(a.washer_id) for a in assignments]
    assigned_washers_details = []
    for a in assignments:
        user = session.get(User, a.washer_id)
        if user:
            assigned_washers_details.append({
                "washer_id": str(a.washer_id),
                "full_name": user.full_name,
                "service_area": user.service_area or '',
                "phone_number": user.phone_number or '',
                "status": a.status.value if hasattr(a.status, 'value') else a.status,
                "assigned_at": a.assigned_at.isoformat() if a.assigned_at else None
            })
        else:
            assigned_washers_details.append({
                "washer_id": str(a.washer_id),
                "full_name": "Unknown Washer",
                "service_area": "",
                "phone_number": "",
                "status": a.status.value if hasattr(a.status, 'value') else a.status,
                "assigned_at": a.assigned_at.isoformat() if a.assigned_at else None
            })

    print(f"\nassigned_washer_ids: {assigned_washer_ids}")
    print(f"assigned_washers_details count: {len(assigned_washers_details)}")
    if assigned_washers_details:
        print("First detail:", assigned_washers_details[0])

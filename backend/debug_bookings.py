import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import Booking, User
from src.models.booking_assignment import BookingAssignment, BookingAssignmentStatus

with Session(engine) as session:
    # Get all bookings
    bookings = session.exec(select(Booking)).all()
    
    print(f"Total bookings: {len(bookings)}")
    print("=" * 100)
    
    for booking in bookings:
        print(f"\nBooking ID: {booking.id}")
        print(f"  Status: {booking.status}")
        print(f"  Service: {booking.service_type}")
        print(f"  Team Size: {booking.team_size}")
        
        # Get assignments
        assignments = session.exec(
            select(BookingAssignment).where(BookingAssignment.booking_id == booking.id)
        ).all()
        
        print(f"  Assignments ({len(assignments)}):")
        for a in assignments:
            washer = session.get(User, a.washer_id)
            print(f"    - Washer: {washer.full_name if washer else 'Unknown'}")
            print(f"      Assignment Status: {a.status}")
            print(f"      Has GPS: {washer.latitude is not None and washer.longitude is not None if washer else False}")

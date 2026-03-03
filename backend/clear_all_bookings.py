import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import Booking
from src.models.booking_assignment import BookingAssignment

with Session(engine) as session:
    # First delete all booking assignments
    assignments = session.exec(select(BookingAssignment)).all()
    print(f"Deleting {len(assignments)} booking assignments...")
    
    for assignment in assignments:
        session.delete(assignment)
    
    session.commit()
    print(f"✓ Deleted {len(assignments)} booking assignments")
    
    # Then delete all bookings
    bookings = session.exec(select(Booking)).all()
    print(f"\nDeleting {len(bookings)} bookings...")
    
    for booking in bookings:
        session.delete(booking)
    
    session.commit()
    print(f"✓ Deleted {len(bookings)} bookings")
    
    print("\n✓ All bookings and assignments cleared successfully!")

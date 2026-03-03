import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import User, UserRole
from src.models.booking_assignment import BookingAssignment

with Session(engine) as session:
    washers = session.exec(select(User).where(User.role == UserRole.WASHER)).all()
    print(f"Total washers: {len(washers)}")
    for w in washers:
        print(f"  - {w.full_name} (ID: {w.id}, Email: {w.email})")
    
    print("\nBooking Assignments:")
    assignments = session.exec(select(BookingAssignment)).all()
    print(f"Total assignments: {len(assignments)}")
    for a in assignments:
        print(f"  - Booking {a.booking_id} -> Washer {a.washer_id} (Status: {a.status})")

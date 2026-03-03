import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import Booking

with Session(engine) as session:
    booking = session.get(Booking, "92f07e3d-3cdc-40e7-b9e6-1a5c58d924a8")
    
    if booking:
        print(f"Booking: {booking.id}")
        print(f"  Status: {booking.status}")
        print(f"  Location: {booking.location}")
        print(f"  Latitude: {booking.latitude}")
        print(f"  Longitude: {booking.longitude}")
        print(f"  Has coords: {booking.latitude is not None and booking.longitude is not None}")
    else:
        print("Booking not found!")

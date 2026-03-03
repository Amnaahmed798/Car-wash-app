import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import Booking

with Session(engine) as session:
    # Get the ACCEPTED booking
    booking = session.exec(
        select(Booking)
        .where(Booking.status == 'ACCEPTED')
    ).first()
    
    if booking:
        print(f"Booking ID: {booking.id}")
        print(f"Service Type: {booking.service_type}")
        print(f"Location: {booking.location}")
        print(f"Current lat: {booking.latitude}, lon: {booking.longitude}")
        
        # Set coordinates for Madinah (Al Amir Mohammed Bin Abdul Aziz Street area)
        # Using approximate coordinates for this area
        booking.latitude = 24.5267  # Madinah, Al Amirah area
        booking.longitude = 39.6142
        
        session.add(booking)
        session.commit()
        
        print(f"\n✓ Updated coordinates to: lat={booking.latitude}, lon={booking.longitude}")
    else:
        print("No ACCEPTED booking found")

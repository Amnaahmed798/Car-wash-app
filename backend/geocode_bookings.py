#!/usr/bin/env python3
"""
Script to geocode booking locations and add coordinates
"""
import os
import asyncio
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import Booking
from src.services.geocoding_service import GeocodingService

async def geocode_missing_bookings():
    """Geocode bookings that don't have coordinates"""
    
    with Session(engine) as session:
        # Get bookings without coordinates
        bookings = session.exec(
            select(Booking)
            .where(Booking.latitude.is_(None))
            .where(Booking.longitude.is_(None))
            .where(Booking.location.isnot(None))
        ).all()
        
        print(f"Found {len(bookings)} bookings without coordinates")
        
        geocoder = GeocodingService()
        updated_count = 0
        
        for booking in bookings:
            print(f"\nGeocoding booking {booking.id}...")
            print(f"  Location: {booking.location[:100]}")
            
            try:
                coords = await geocoder.geocode_address(booking.location)
                if coords:
                    booking.latitude = coords[0]
                    booking.longitude = coords[1]
                    session.add(booking)
                    updated_count += 1
                    print(f"  ✓ Coordinates: {coords[0]}, {coords[1]}")
                else:
                    print(f"  ✗ Could not geocode location")
            except Exception as e:
                print(f"  ✗ Error: {e}")
        
        if updated_count > 0:
            session.commit()
            print(f"\n✓ Successfully geocoded {updated_count} bookings")
        else:
            print(f"\n✗ No bookings were geocoded")

if __name__ == "__main__":
    asyncio.run(geocode_missing_bookings())

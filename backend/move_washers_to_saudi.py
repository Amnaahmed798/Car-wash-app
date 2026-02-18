"""
Script to move all existing washers to Saudi Arabia locations for testing
"""

import os
from sqlmodel import Session, select
from datetime import datetime

# Set environment to use production database
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.models.auth_models import User, UserRole
from src.database import engine

# Saudi Arabia cities - washers will be randomly assigned to these locations
SAUDI_CITIES = [
    {"name": "Riyadh", "lat": 24.7136, "lon": 46.6753},
    {"name": "Jeddah", "lat": 21.5433, "lon": 39.1728},
    {"name": "Dammam", "lat": 26.3838, "lon": 50.1182},
    {"name": "Mecca", "lat": 21.3891, "lon": 39.8579},
    {"name": "Medina", "lat": 24.5247, "lon": 39.5692},
]

def move_washers_to_saudi():
    """Update all existing washers with Saudi Arabia coordinates"""
    with Session(engine) as session:
        # Get all washers
        washers = session.exec(select(User).where(User.role == UserRole.WASHER)).all()

        print(f"Found {len(washers)} washers")
        print("=" * 80)

        if len(washers) == 0:
            print("No washers found in database!")
            return

        # Assign each washer to a Saudi city (round-robin)
        updated_count = 0
        for i, washer in enumerate(washers):
            city = SAUDI_CITIES[i % len(SAUDI_CITIES)]

            print(f"\nWasher: {washer.full_name} (ID: {washer.id})")
            print(f"  Current: lat={washer.latitude}, lon={washer.longitude}, service_area={washer.service_area}")
            print(f"  Moving to: {city['name']} (lat: {city['lat']}, lon: {city['lon']})")

            washer.latitude = city['lat']
            washer.longitude = city['lon']
            washer.service_area = city['name']
            session.add(washer)
            session.commit()
            session.refresh(washer)
            updated_count += 1

        print("\n" + "=" * 80)
        print(f"✅ Successfully moved {updated_count} washers to Saudi Arabia locations!")

        # Show summary
        print("\n📊 Updated Washers Summary:")
        print("-" * 80)
        print(f"{'Name':<30} | {'City':<15} | {'Latitude':<12} | {'Longitude':<12}")
        print("-" * 80)

        all_washers = session.exec(select(User).where(User.role == UserRole.WASHER)).all()
        for w in all_washers:
            print(f"{w.full_name:<30} | {w.service_area:<15} | {w.latitude:<12.6f} | {w.longitude:<12.6f}")

if __name__ == "__main__":
    move_washers_to_saudi()

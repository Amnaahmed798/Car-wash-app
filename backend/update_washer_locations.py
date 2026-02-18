#!/usr/bin/env python3
"""
Update washer locations across various Saudi cities
"""

import sys
import os
import random
from sqlmodel import Session, select
from src.database import engine
from src.models.auth_models import User, UserRole

# Saudi city coordinates (approximate city centers)
SAUDI_CITIES = {
    "riyadh": {"latitude": 24.7136, "longitude": 46.6753},
    "jeddah": {"latitude": 21.5433, "longitude": 39.1728},
    "dammam": {"latitude": 26.4367, "longitude": 50.1039},
    "mecca": {"latitude": 21.4225, "longitude": 39.8262},
    "medina": {"latitude": 24.5247, "longitude": 39.5692},
    "khobar": {"latitude": 26.2174, "longitude": 50.2011},
    "tabuk": {"latitude": 28.3831, "longitude": 36.5831},
    "abha": {"latitude": 18.2164, "longitude": 42.5053},
    "najran": {"latitude": 17.4700, "longitude": 44.1260},
    "jizan": {"latitude": 16.8926, "longitude": 42.5520},
    "hail": {"latitude": 27.5167, "longitude": 41.6833},
    "taif": {"latitude": 21.2700, "longitude": 40.4158},
}

def list_washers():
    """List all washers with their current coordinates"""
    with Session(engine) as session:
        washers = session.exec(select(User).where(User.role == UserRole.WASHER)).all()

        print(f"\n=== Total Washers: {len(washers)} ===\n")
        for i, washer in enumerate(washers, 1):
            print(f"{i}. {washer.full_name} ({washer.email})")
            print(f"   Service Area: {washer.service_area or 'Not set'}")
            print(f"   Current Location: {washer.latitude}, {washer.longitude}")
            print()

def update_washer_locations():
    """Update each washer with realistic coordinates based on their service area"""

    with Session(engine) as session:
        washers = session.exec(select(User).where(User.role == UserRole.WASHER)).all()

        print(f"\n=== Updating {len(washers)} washers ===\n")

        for washer in washers:
            # Determine city based on service area or assign randomly
            service_area = washer.service_area or ""

            # Choose city
            if "riyadh" in service_area.lower():
                city_key = "riyadh"
            elif "jeddah" in service_area.lower():
                city_key = "jeddah"
            elif "dammam" in service_area.lower() or "khobar" in service_area.lower():
                city_key = random.choice(["dammam", "khobar"])
            elif "mecca" in service_area.lower() or "makkah" in service_area.lower():
                city_key = "mecca"
            elif "medina" in service_area.lower() or "madinah" in service_area.lower():
                city_key = "medina"
            elif "abha" in service_area.lower():
                city_key = "abha"
            elif "tabuk" in service_area.lower():
                city_key = "tabuk"
            elif "najran" in service_area.lower():
                city_key = "najran"
            elif "jizan" in service_area.lower():
                city_key = "jizan"
            elif "hail" in service_area.lower():
                city_key = "hail"
            elif "taif" in service_area.lower():
                city_key = "taif"
            else:
                # Assign random city from the list
                city_key = random.choice(list(SAUDI_CITIES.keys()))

            city = SAUDI_CITIES[city_key]

            # Add small random offset (±0.05 degrees ≈ ±5km) to create variety within city
            lat_offset = random.uniform(-0.05, 0.05)
            lng_offset = random.uniform(-0.05, 0.05)

            new_lat = round(city["latitude"] + lat_offset, 6)
            new_lng = round(city["longitude"] + lng_offset, 6)

            # Update washer
            washer.latitude = new_lat
            washer.longitude = new_lng

            session.add(washer)
            print(f"✓ {washer.full_name}: {new_lat}, {new_lng} (based on {service_area})")

        session.commit()
        print(f"\n✅ All washers updated successfully!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--update":
        update_washer_locations()
    else:
        list_washers()
        print("\nTo update all washers with realistic Saudi coordinates, run:")
        print("  python update_washer_locations.py --update")

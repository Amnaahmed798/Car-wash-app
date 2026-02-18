"""
Script to identify and fix bookings with incorrect (Riyadh) coordinates that should be in other Saudi cities
"""

import os
from sqlmodel import Session, select

os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.models.auth_models import User, Booking
from src.database import engine

# Saudi city coordinates
CITY_COORDS = {
    'riyadh': {'lat': 24.7136, 'lon': 46.6753},
    'madinah': {'lat': 24.5247, 'lon': 39.5692},
    'medina': {'lat': 24.5247, 'lon': 39.5692},
    'jeddah': {'lat': 21.5433, 'lon': 39.1728},
    'dammam': {'lat': 26.3838, 'lon': 50.1182},
    'mecca': {'lat': 21.3891, 'lon': 39.8579},
    'makkah': {'lat': 21.3891, 'lon': 39.8579},
}

def detect_city(location: str) -> tuple:
    """Detect city from location string and return (city_name, lat, lon)"""
    if not location:
        return None

    location_lower = location.lower()

    # Direct city name matching
    for city_key, coords in CITY_COORDS.items():
        if city_key in location_lower:
            return city_key, coords['lat'], coords['lon']

    # Arabic city detection
    if 'المدينة' in location or 'المدينة المنورة' in location:
        return 'madinah', CITY_COORDS['madinah']['lat'], CITY_COORDS['madinah']['lon']
    if 'مكة' in location or 'مكّة' in location or 'مكة المكرمة' in location:
        return 'mecca', CITY_COORDS['mecca']['lat'], CITY_COORDS['mecca']['lon']
    if 'جدة' in location or 'jeddah' in location_lower:
        return 'jeddah', CITY_COORDS['jeddah']['lat'], CITY_COORDS['jeddah']['lon']
    if 'الرياض' in location or 'riyadh' in location_lower:
        return 'riyadh', CITY_COORDS['riyadh']['lat'], CITY_COORDS['riyadh']['lon']
    if 'دمام' in location or 'dammam' in location_lower:
        return 'dammam', CITY_COORDS['dammam']['lat'], CITY_COORDS['dammam']['lon']

    return None

def fix_incorrect_coords():
    """Fix bookings that have Riyadh coordinates but different location"""
    with Session(engine) as session:
        # Get all bookings with coordinates
        bookings = session.exec(select(Booking).where(Booking.latitude.is_not(None))).all()

        print(f"Found {len(bookings)} bookings with coordinates")
        print("=" * 100)

        fixed_count = 0
        riyadh_fallbacks = 0

        for booking in bookings:
            location = booking.location

            if not location:
                continue

            # Check if it's using Riyadh coordinates (the problematic fallback)
            is_riyadh_coords = (
                abs(booking.latitude - 24.7136) < 0.01 and
                abs(booking.longitude - 46.6753) < 0.01
            )

            if is_riyadh_coords:
                # Check if location text indicates a different city
                city_info = detect_city(location)
                if city_info:
                    city_name, correct_lat, correct_lon = city_info
                    print(f"\nBooking {str(booking.id)[:12]}...")
                    print(f"  Location text: {location[:80]}")
                    print(f"  ❌ Has Riyadh coords but should be {city_name}")
                    print(f"  Fixing: ({booking.latitude}, {booking.longitude}) -> ({correct_lat}, {correct_lon})")

                    booking.latitude = correct_lat
                    booking.longitude = correct_lon
                    session.add(booking)
                    session.commit()
                    fixed_count += 1
                else:
                    print(f"\nBooking {str(booking.id)[:12]}...")
                    print(f"  Location text: {location[:80]}")
                    print(f"  ⚠️ Has Riyadh coords but city unclear - leaving as is")
                    riyadh_fallbacks += 1

        print("\n" + "=" * 100)
        print(f"✅ Fixed {fixed_count} bookings with incorrect Riyadh coordinates")
        print(f"⚠️  {riyadh_fallbacks} bookings still have Riyadh coords (city unclear from location text)")

        # Show summary of all fixed bookings
        if fixed_count > 0:
            print("\n📊 Fixed Bookings:")
            print("-" * 100)
            print(f"{'ID':<12} | {'Location':<50} | {'New Lat':<12} | {'New Lon':<12}")
            print("-" * 100)

            # Re-query to show latest
            fixed_bookings = session.exec(select(Booking).where(Booking.latitude.is_not(None))).all()
            for b in fixed_bookings:
                # Only show recently fixed ones (location matching cities we fixed)
                city_info = detect_city(b.location or '')
                if city_info:
                    lat = f"{b.latitude:.6f}"
                    lon = f"{b.longitude:.6f}"
                    loc_display = (b.location or '')[:50]
                    print(f"{str(b.id)[:12]:<12} | {loc_display:<50} | {lat:<12} | {lon:<12}")

if __name__ == "__main__":
    fix_incorrect_coords()

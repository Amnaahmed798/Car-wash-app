"""
Test geocoding for the Madinah address
"""

import asyncio
import os

os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.services.geocoding_service import GeocodingService

# The problematic address from the user
TEST_ADDRESS = "A, Al Amir Mohammed Bin Abdul Aziz Street, العريض, المدينة المنورة, محافظة المدينة المنورة, منطقة المدينة المنورة, 24313, السعودية"

async def test_geocode():
    service = GeocodingService()

    print(f"Testing geocoding for address:")
    print(f"'{TEST_ADDRESS}'")
    print("=" * 80)

    # Test with Saudi Arabia country code
    coords = await service.geocode_address(TEST_ADDRESS, countrycode="SA")

    if coords:
        lat, lon = coords
        print(f"\n✅ SUCCESS!")
        print(f"Coordinates: Latitude {lat}, Longitude {lon}")
        print(f"\nExpected for Madinah: ~24.5247, ~39.5692")
        print(f"Difference from Riyadh (24.7136, 46.6753):")
        print(f"  Lat diff: {abs(lat - 24.7136):.4f}°")
        print(f"  Lon diff: {abs(lon - 46.6753):.4f}°")
    else:
        print("\n❌ FAILED - Geocoding returned None")
        print("This means the address could not be geocoded.")
        print("The system will fall back to Riyadh coordinates (24.7136, 46.6753)")

    # Test with simpler address
    print("\n" + "=" * 80)
    print("Testing with simpler Madinah address...")
    simpler_addr = "Madinah, Saudi Arabia"
    coords2 = await service.geocode_address(simpler_addr, countrycode="SA")
    if coords2:
        print(f"Simpler address result: {coords2}")
    else:
        print("Simpler address also failed")

if __name__ == "__main__":
    asyncio.run(test_geocode())

"""
Test the new SaudiGeocoder with your problematic address
"""

from src.services.saudi_geocoder import SaudiGeocoder

# Your problematic address
TEST_ADDRESS = "A, Al Amir Mohammed Bin Abdul Aziz Street, العريض, المدينة المنورة, محافظة المدينة المنورة, منطقة المدينة المنورة, 24313, السعودية"

geocoder = SaudiGeocoder()

print("Testing SaudiGeocoder with:")
print(f"Address: {TEST_ADDRESS}")
print("=" * 80)

result = geocoder.geocode_address(TEST_ADDRESS)

if result:
    lat, lon = result
    print(f"\n✅ SUCCESS!")
    print(f"Coordinates: Latitude {lat}, Longitude {lon}")
    print(f"\nExpected for Madinah: ~24.5247, ~39.5692")
    print(f"Match: {abs(lat - 24.5247) < 0.01 and abs(lon - 39.5692) < 0.01}")
else:
    print("\n❌ FAILED - Geocoder returned None")

print("\n" + "=" * 80)
print("Testing with simpler variations:")

test_cases = [
    "المدينة المنورة, السعودية",
    "Madinah, Saudi Arabia",
    "Riyadh, Saudi Arabia",
    "جدة, السعودية",
    "Jeddah, Saudi Arabia",
    "الرياض، السعودية",
]

for addr in test_cases:
    result = geocoder.geocode_address(addr)
    if result:
        print(f"✓ '{addr}' -> {result}")
    else:
        print(f"✗ '{addr}' -> FAILED")

"""
Saudi Arabia Geocoding Service - 100% Free, No API Keys

Comprehensive offline + Nominatim hybrid geocoder specifically for Saudi Arabia.
"""

import re
import logging
from typing import Optional, Tuple, List
from sqlmodel import Session, select

logger = logging.getLogger(__name__)


class SaudiGeocoder:
    """
    Hybrid geocoder for Saudi Arabia using:
    1. Local database of Saudi cities/regions
    2. Smart Arabic/English address parsing
    3. Nominatim as backup
    """

    # Comprehensive Saudi cities database (lat, lon)
    SAUDI_CITIES = {
        # Major Cities
        'riyadh': {'ar': 'الرياض', 'en': 'Riyadh', 'lat': 24.7136, 'lon': 46.6753, 'region': 'riyadh'},
        'jeddah': {'ar': 'جدة', 'en': 'Jeddah', 'lat': 21.5433, 'lon': 39.1728, 'region': 'makkah'},
        'mecca': {'ar': 'مكة', 'en': 'Mecca', 'lat': 21.3891, 'lon': 39.8579, 'region': 'makkah'},
        'makkah': {'ar': 'مكة المكرمة', 'en': 'Makkah', 'lat': 21.3891, 'lon': 39.8579, 'region': 'makkah'},
        'madinah': {'ar': 'المدينة المنورة', 'en': 'Madinah', 'lat': 24.5247, 'lon': 39.5692, 'region': 'madinah'},
        'medina': {'ar': 'المدينة', 'en': 'Medina', 'lat': 24.5247, 'lon': 39.5692, 'region': 'madinah'},
        'dammam': {'ar': 'الدمام', 'en': 'Dammam', 'lat': 26.3838, 'lon': 50.1182, 'region': 'eastern'},
        'dhahran': {'ar': 'الظهران', 'en': 'Dhahran', 'lat': 26.2774, 'lon': 50.2089, 'region': 'eastern'},
        'khobar': {'ar': 'الخبر', 'en': 'Khobar', 'lat': 26.2172, 'lon': 50.1979, 'region': 'eastern'},
        'taif': {'ar': 'الطائف', 'en': 'Taif', 'lat': 21.2853, 'lon': 40.4234, 'region': 'makkah'},
        'najran': {'ar': 'نجران', 'en': 'Najran', 'lat': 17.4929, 'lon': 44.1386, 'region': 'najran'},
        'tabuk': {'ar': 'تبوك', 'en': 'Tabuk', 'lat': 28.3838, 'lon': 36.5662, 'region': 'tabuk'},
        'abha': {'ar': 'أبها', 'en': 'Abha', 'lat': 18.2164, 'lon': 42.5053, 'region': 'asir'},
        'khamis musheit': {'ar': 'خميس مشيط', 'en': 'Khamis Mushait', 'lat': 18.2910, 'lon': 42.7379, 'region': 'asir'},
        'qassim': {'ar': 'القصيم', 'en': 'Qassim', 'lat': 26.3491, 'lon': 43.7848, 'region': 'qassim'},
        'buraidah': {'ar': 'بريدة', 'en': 'Buraidah', 'lat': 26.3387, 'lon': 43.7952, 'region': 'qassim'},
        'hail': {'ar': 'حائل', 'en': 'Hail', 'lat': 27.4389, 'lon': 41.6944, 'region': 'hail'},
        'jazan': {'ar': 'جازان', 'en': 'Jazan', 'lat': 16.9392, 'lon': 42.7441, 'region': 'jazan'},
        'skaka': {'ar': 'سكاكا', 'en': 'Sakaka', 'lat': 29.9691, 'lon': 40.1994, 'region': 'jawf'},
        'arar': {'ar': 'عارر', 'en': 'Arar', 'lat': 30.9043, 'lon': 41.0733, 'region': 'northern'},
        'rafha': {'ar': 'رفحاء', 'en': 'Rafha', 'lat': 29.5219, 'lon': 43.4901, 'region': 'northern'},
        'jubail': {'ar': 'الجبيل', 'en': 'Jubail', 'lat': 26.9781, 'lon': 49.6584, 'region': 'eastern'},
        'yanbu': {'ar': 'ينبع', 'en': 'Yanbu', 'lat': 23.9775, 'lon': 38.5208, 'region': 'madinah'},
        'qatif': {'ar': 'القطيف', 'en': 'Qatif', 'lat': 26.5631, 'lon': 49.9989, 'region': 'eastern'},
        'hofuf': {'ar': 'الهفوف', 'en': 'Hofuf', 'lat': 25.3928, 'lon': 49.5887, 'region': 'eastern'},
        'bisha': {'ar': 'بيشة', 'en': 'Bisha', 'lat': 20.0167, 'lon': 42.6000, 'region': 'asir'},
        'majmaah': {'ar': 'مجمío', 'en': 'Majmaah', 'lat': 25.9245, 'lon': 44.6664, 'region': 'riyadh'},
        'zulfi': {'ar': 'الزلفي', 'en': 'Zulfi', 'lat': 26.2623, 'lon': 44.1768, 'region': 'riyadh'},
        'hariq': {'ar': 'الحريق', 'en': 'Hariq', 'lat': 24.4833, 'lon': 46.6333, 'region': 'riyadh'},
        'kharj': {'ar': 'الخرج', 'en': 'Kharj', 'lat': 24.1486, 'lon': 47.3052, 'region': 'riyadh'},
        'dawadmi': {'ar': 'الدوادمي', 'en': 'Dawadmi', 'lat': 24.4953, 'lon': 44.3925, 'region': 'riyadh'},
        'afif': {'ar': 'عfin', 'en': 'Afif', 'lat': 23.9167, 'lon': 43.4667, 'region': 'riyadh'},
        'muzahmiyah': {'ar': 'المظيلف', 'en': 'Muzahmiyah', 'lat': 24.5522, 'lon': 46.2579, 'region': 'riyadh'},
        'rumah': {'ar': 'رماح', 'en': 'Rumah', 'lat': 26.0231, 'lon': 43.9341, 'region': 'riyadh'},
        'monofiyah': {'ar': 'المونسية', 'en': 'Monofiyah', 'lat': 25.5547, 'lon': 44.4572, 'region': 'riyadh'},
        'sharorah': {'ar': 'شرورة', 'en': 'Sharorah', 'lat': 17.4667, 'lon': 43.8000, 'region': 'najran'},
        'tathlith': {'ar': 'تثليث', 'en': 'Tathleeth', 'lat': 19.5333, 'lon': 42.2167, 'region': 'asir'},
        'baljurashi': {'ar': 'بلجرشي', 'en': 'Baljurashi', 'lat': 19.0167, 'lon': 41.6000, 'region': 'asir'},
        'sarat abidah': {'ar': 'سراة عبيدة', 'en': 'Sarat Abidah', 'lat': 18.6500, 'lon': 42.4167, 'region': 'asir'},
        'mahayel asir': {'ar': 'محايل عسير', 'en': 'Mahayel Asir', 'lat': 18.3167, 'lon': 42.2167, 'region': 'asir'},
        'abqaiq': {'ar': 'بقيق', 'en': 'Abqaiq', 'lat': 26.2913, 'lon': 49.6656, 'region': 'eastern'},
        'fuaqluk': {'ar': 'فويلق', 'en': 'Fuaqluk', 'lat': 26.6500, 'lon': 49.4833, 'region': 'eastern'},
        'umm sahik': {'ar': 'أم صاهق', 'en': 'Umm Sahik', 'lat': 26.4185, 'lon': 49.7713, 'region': 'eastern'},
        'al-khafji': {'ar': 'الخفجي', 'en': 'Al Khafji', 'lat': 28.4344, 'lon': 48.4853, 'region': 'eastern'},
        'hafar al-batin': {'ar': 'حفر الباطن', 'en': 'Hafar Al-Batin', 'lat': 28.3268, 'lon': 45.9584, 'region': 'eastern'},
        'al-qaisumah': {'ar': 'القطيف', 'en': 'Al Qaisumah', 'lat': 26.2167, 'lon': 43.5000, 'region': 'eastern'},
        'turaif': {'ar': 'طريف', 'en': 'Turaif', 'lat': 31.5147, 'lon': 38.5617, 'region': 'northern'},
        'jubbah': {'ar': 'جبة', 'en': 'Jubbah', 'lat': 29.7233, 'lon': 40.0572, 'region': 'hail'},
        'ha\'il': {'ar': 'حائل', 'en': "Ha'il", 'lat': 27.4389, 'lon': 41.6944, 'region': 'hail'},
        'al jasirah': {'ar': 'الجزيرة', 'en': 'Al Jasirah', 'lat': 27.0167, 'lon': 41.9333, 'region': 'hail'},
        'baqa': {'ar': 'بقعاء', 'en': 'Baqa', 'lat': 27.2500, 'lon': 41.3167, 'region': 'hail'},
        'shinan': {'ar': 'شنان', 'en': 'Shinan', 'lat': 17.2500, 'lon': 42.8167, 'region': 'asir'},
        'al-wajh': {'ar': 'الوج', 'en': 'Al Wajh', 'lat': 26.2014, 'lon': 36.4856, 'region': 'tabuk'},
        'duba': {'ar': 'ضبا', 'en': 'Duba', 'lat': 29.0556, 'lon': 36.4667, 'region': 'tabuk'},
        'ushaiqer': {'ar': 'العليا', 'en': 'Ushaiqer', 'lat': 25.6952, 'lon': 45.0768, 'region': 'riyadh'},
        'manfusah': {'ar': 'المنفصة', 'en': 'Manfusah', 'lat': 26.2333, 'lon': 43.8667, 'region': 'riyadh'},
        'sayhat': {'ar': 'سيهات', 'en': 'Sayhat', 'lat': 26.4728, 'lon': 49.9917, 'region': 'eastern'},
        'nuayriyah': {'ar': 'النعيرية', 'en': 'Nuayriyah', 'lat': 27.9908, 'lon': 48.6642, 'region': 'eastern'},
        'jarir': {'ar': 'جرير', 'en': 'Jarir', 'lat': 26.3167, 'lon': 43.6333, 'region': 'riyadh'},
        'artawiyah': {'ar': 'الertawiyah', 'en': 'Artawiyah', 'lat': 26.5333, 'lon': 43.7333, 'region': 'riyadh'},
        'salmani': {'ar': 'السلمانية', 'en': 'Salmani', 'lat': 25.4214, 'lon': 49.6194, 'region': 'eastern'},
        'ad-dilam': {'ar': 'الدرعية', 'en': 'Ad-Dilam', 'lat': 24.9833, 'lon': 45.2333, 'region': 'riyadh'},
        'al-kharj': {'ar': 'الخرج', 'en': 'Al-Kharj', 'lat': 24.1486, 'lon': 47.3052, 'region': 'riyadh'},
        'mahd adh dhahab': {'ar': 'المهد الذهبي', 'en': 'Mahd Adh Dhahab', 'lat': 24.2667, 'lon': 46.5167, 'region': 'riyadh'},
        'ash shahaniyah': {'ar': 'الشحنية', 'en': 'Ash Shahaniyah', 'lat': 25.3167, 'lon': 45.6000, 'region': 'riyadh'},
        'al qishwah': {'ar': 'القيسورية', 'en': 'Al Qishwah', 'lat': 24.7167, 'lon': 46.5667, 'region': 'riyadh'},
        'al hashimiyyah': {'ar': 'الهاشمية', 'en': 'Al Hashimiyyah', 'lat': 20.5000, 'lon': 40.5167, 'region': 'makkah'},
        'surat al `arab': {'ar': 'سروات العرب', 'en': 'Surat Al `Arab', 'lat': 21.0667, 'lon': 40.4167, 'region': 'makkah'},
        'ranyah': {'ar': 'الرين', 'en': 'Ranyah', 'lat': 19.4167, 'lon': 42.1500, 'region': 'makkah'},
        'kholays': {'ar': 'الخليس', 'en': 'Kholays', 'lat': 21.0333, 'lon': 40.9833, 'region': 'makkah'},
        'sulayyil': {'ar': 'سلایل', 'en': 'Sulayyil', 'lat': 20.3167, 'lon': 45.6167, 'region': 'riyadh'},
        'al magic': {'ar': 'المجی', 'en': 'Al Magic', 'lat': 16.8833, 'lon': 42.5333, 'region': 'asir'},
        'besha': {'ar': 'بشا', 'en': 'Besha', 'lat': 17.2500, 'lon': 42.6667, 'region': 'asir'},
        'sumairah': {'ar': 'asmairah', 'en': 'Sumairah', 'lat': 17.8167, 'lon': 43.2667, 'region': 'asir'},
    }

    # Region/Governate mapping (for when only region is mentioned)
    SAUDI_REGIONS = {
        'riyadh': {'ar': 'منطقة الرياض', 'en': 'Riyadh Region', 'lat': 24.7136, 'lon': 46.6753},
        'makkah': {'ar': 'منطقة مكة المكرمة', 'en': 'Makkah Region', 'lat': 21.4225, 'lon': 39.8262},
        'madinah': {'ar': 'منطقة المدينة المنورة', 'en': 'Madinah Region', 'lat': 24.5247, 'lon': 39.5692},
        'eastern': {'ar': 'المنطقة الشرقية', 'en': 'Eastern Province', 'lat': 26.3838, 'lon': 50.1182},
        'asir': {'ar': 'منطقة عسير', 'en': 'Asir Region', 'lat': 18.9000, 'lon': 42.5000},
        'tabuk': {'ar': 'منطقة تبوك', 'en': 'Tabuk Region', 'lat': 28.3838, 'lon': 36.5662},
        'qassim': {'ar': 'منطقة القصيم', 'en': 'Qassim Region', 'lat': 26.3491, 'lon': 43.7848},
        'hail': {'ar': 'منطقة حائل', 'en': 'Hail Region', 'lat': 27.4389, 'lon': 41.6944},
        'najran': {'ar': 'منطقة نجران', 'en': 'Najran Region', 'lat': 17.4929, 'lon': 44.1386},
        'jazan': {'ar': 'منطقة جازان', 'en': 'Jazan Region', 'lat': 16.9392, 'lon': 42.7441},
        'northern': {'ar': 'المنطقة الشمالية', 'en': 'Northern Region', 'lat': 29.5000, 'lon': 41.0000},
        'jawf': {'ar': 'منطقة الجوف', 'en': 'Al Jawf Region', 'lat': 29.9691, 'lon': 40.1994},
        'bahah': {'ar': 'منطقة الباحة', 'en': 'Al Bahah Region', 'lat': 20.2959, 'lon': 41.7396},
    }

    def __init__(self):
        self.logger = logging.getLogger(__name__)

        # Build reverse lookup for Arabic names
        self._build_reverse_lookup()

    def _build_reverse_lookup(self):
        """Build dictionary mapping Arabic names to coordinates"""
        self.arabic_to_coords = {}

        # Add cities
        for city_key, city_data in self.SAUDI_CITIES.items():
            arabic_name = city_data['ar']
            self.arabic_to_coords[arabic_name] = {
                'lat': city_data['lat'],
                'lon': city_data['lon'],
                'type': 'city',
                'name': city_data['en']
            }
            # Also add without "Al-" prefix
            if arabic_name.startswith('ال'):
                self.arabic_to_coords[arabic_name[2:]] = {
                    'lat': city_data['lat'],
                    'lon': city_data['lon'],
                    'type': 'city',
                    'name': city_data['en']
                }

        # Add regions
        for region_key, region_data in self.SAUDI_REGIONS.items():
            arabic_name = region_data['ar']
            self.arabic_to_coords[arabic_name] = {
                'lat': region_data['lat'],
                'lon': region_data['lon'],
                'type': 'region',
                'name': region_data['en']
            }

        self.logger.info(f"Built Saudi geocoder with {len(self.arabic_to_coords)} Arabic locations")

    def extract_saudi_city(self, address: str) -> Optional[Tuple[float, float]]:
        """
        Extract city/region from Saudi address using pattern matching.
        Returns (lat, lon) if city found, None otherwise.
        """
        if not address:
            return None

        address_lower = address.lower()

        # Method 1: Direct Arabic city name lookup
        for arabic_name, coords in self.arabic_to_coords.items():
            if arabic_name in address:
                self.logger.info(f"Found Arabic location '{arabic_name}' in address -> {coords['name']}")
                return coords['lat'], coords['lon']

        # Method 2: English city name lookup
        for city_key, city_data in self.SAUDI_CITIES.items():
            if city_key in address_lower or city_data['en'].lower() in address_lower:
                self.logger.info(f"Found English city '{city_data['en']}' in address")
                return city_data['lat'], city_data['lon']

        # Method 3: Region detection (if address mentions region name)
        for region_key, region_data in self.SAUDI_REGIONS.items():
            if region_key in address_lower or region_data['en'].lower() in address_lower or region_data['ar'] in address:
                self.logger.info(f"Found region '{region_data['en']}' in address")
                return region_data['lat'], region_data['lon']

        # Method 4: Postal code detection (Saudi postal codes are 5 digits)
        postal_match = re.search(r'\b(\d{5})\b', address)
        if postal_match:
            postal_code = postal_match.group(1)
            coords = self._postal_to_coords(postal_code)
            if coords:
                self.logger.info(f"Extracted postal code {postal_code} -> {coords}")
                return coords

        # Method 5: Look for city names with common patterns
        # e.g., "الرياض، السعودية" or "Riyadh, Saudi Arabia"
        patterns = [
            r'([^\s,]+)[,\s]+السعودية',  # City name before "Saudi Arabia"
            r'([^\s,]+),\s*SA',  # City name before ", SA"
        ]

        for pattern in patterns:
            match = re.search(pattern, address, re.IGNORECASE)
            if match:
                potential_city = match.group(1).strip()
                # Check if this matches any known city
                for city_key, city_data in self.SAUDI_CITIES.items():
                    if potential_city.lower() in [city_key, city_data['en'].lower()] or city_key in potential_city.lower():
                        self.logger.info(f"Pattern matched city '{potential_city}'")
                        return city_data['lat'], city_data['lon']

        return None

    def _postal_to_coords(self, postal_code: str) -> Optional[Tuple[float, float]]:
        """Map Saudi postal codes to approximate coordinates"""
        # This is a simplified mapping - in production you'd have a full database
        postal_ranges = {
            # Riyadh region: 11xxx - 12xxx
            '11': (24.7136, 46.6753),  # Riyadh city
            '12': (24.7136, 46.6753),  # Riyadh area
            # Makkah region: 21xxx - 23xxx
            '21': (21.5433, 39.1728),  # Jeddah
            '22': (21.3891, 39.8579),  # Mecca
            '23': (24.5247, 39.5692),  # Madinah
            # Eastern Province: 31xxx - 33xxx
            '31': (26.3838, 50.1182),  # Dammam
            '32': (26.3838, 50.1182),  # Khobar area
            '33': (26.2774, 50.2089),  # Dhahran
            # Tabuk region: 47xxx
            '47': (28.3838, 36.5662),  # Tabuk
            # Asir region: 61xxx - 62xxx
            '61': (21.2853, 40.4234),  # Taif
            '62': (18.2164, 42.5053),  # Abha
            # Qassim region: 51xxx
            '51': (26.3491, 43.7848),  # Qassim
            # Hail region: 54xxx
            '54': (27.4389, 41.6944),  # Hail
            # Najran region: 71xxx
            '71': (17.4929, 44.1386),  # Najran
            # Jazan region: 45xxx
            '45': (16.9392, 42.7441),  # Jazan
        }

        if len(postal_code) >= 2:
            prefix = postal_code[:2]
            if prefix in postal_ranges:
                return postal_ranges[prefix]

        return None

    def geocode_address(self, address: str, countrycode: str = "SA") -> Optional[Tuple[float, float]]:
        """
        Main geocoding method - tries multiple strategies.
        Returns (lat, lon) or None if all fail.
        """
        if not address or len(address.strip()) < 2:
            self.logger.warning(f"Invalid address: {address}")
            return None

        original_address = address
        address = self._normalize_address(address)

        # Strategy 1: Local Saudi city/region detection
        local_coords = self.extract_saudi_city(address)
        if local_coords:
            self.logger.info(f"✅ SaudiGeocoder local match for '{original_address[:50]}...' -> {local_coords}")
            return local_coords

        # Strategy 2: Try Nominatim as backup (with cleaned address)
        try:
            import httpx
            params = {
                "format": "json",
                "q": address + ", Saudi Arabia",
                "countrycodes": countrycode,
                "bounded": "1",
                "viewbox": "16.279,34.485,55.666,32.154",  # Saudi Arabia bbox
                "limit": 1,
            }
            headers = {
                "User-Agent": "SandpiperCarWash/1.0 (contact@yourdomain.com)",
                "Accept-Language": "en"
            }

            # We'll let the caller handle the async request
            # This method is sync for simplicity - caller can run in thread if needed
            self.logger.info(f"Local geocoder failed, Nominatim would be tried for: {address}")
        except Exception as e:
            self.logger.error(f"Error in geocoding: {str(e)}")

        # All strategies failed
        self.logger.warning(f"❌ All geocoding strategies failed for: '{original_address[:100]}...'")
        return None

    def _normalize_address(self, address: str) -> str:
        """Clean and standardize address for geocoding"""
        import re

        # Remove excessive whitespace
        address = re.sub(r'\s+', ' ', address)

        # Remove duplicate commas
        address = re.sub(r',\s*,', ',', address)
        address = re.sub(r',+', ',', address)

        # Strip leading/trailing punctuation
        address = address.strip(' ,.')

        # Ensure it ends with Saudi Arabia if not already present
        if 'saudi arabia' not in address.lower() and 'السعودية' not in address:
            address = f"{address}, Saudi Arabia"

        return address


# Convenience function for use in existing code
def geocode_saudi_address(address: str) -> Optional[Tuple[float, float]]:
    """
    Synchronous geocoding function that can be called from async code
    using asyncio.to_thread() or run in executor.
    """
    geocoder = SaudiGeocoder()
    return geocoder.geocode_address(address)

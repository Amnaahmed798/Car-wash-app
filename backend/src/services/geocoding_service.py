"""
Geocoding service to convert addresses to coordinates using Nominatim (OpenStreetMap).
"""

import httpx
import logging
from typing import Optional, Tuple
from sqlalchemy.orm import Session
from sqlmodel import select
import asyncio
from asyncio import sleep

from ..models.auth_models import User, Booking, UserRole

logger = logging.getLogger(__name__)


class GeocodingService:
    """Service for geocoding addresses to coordinates"""

    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    NOMINATIM_REVERSE_URL = "https://nominatim.openstreetmap.org/reverse"
    USER_AGENT = "SandpiperCarWash/1.0"

    SAUDI_ARABIA_BBOX = "16.279,34.485,55.666,32.154"  # [minLon,minLat,maxLon,maxLat]

    async def geocode_address(self, address: str, countrycode: str = "SA") -> Optional[Tuple[float, float]]:
        """
        Convert an address to latitude and longitude coordinates.

        Args:
            address: The address to geocode
            countrycode: Country code to limit search (default: SA for Saudi Arabia)

        Returns:
            Tuple of (latitude, longitude) or None if not found
        """
        if not address or len(address.strip()) < 2:
            logger.warning(f"Invalid address for geocoding: {address}")
            return None

        # Clean and normalize the address
        cleaned_address = self._clean_address(address)
        logger.info(f"Cleaned address: '{address}' -> '{cleaned_address}'")

        try:
            params = {
                "format": "json",
                "q": cleaned_address,
                "countrycodes": countrycode,
                # "bounded": "1",  # Disabled - too restrictive for Saudi addresses
                # "viewbox": self.SAUDI_ARABIA_BBOX,
                "limit": 1,
            }

            headers = {
                "User-Agent": self.USER_AGENT,
                "Accept-Language": "en"  # Request English results for better matching
            }

            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(self.NOMINATIM_URL, params=params, headers=headers)

                if response.status_code != 200:
                    logger.error(f"Nominatim API error: {response.status_code} for address: {address}")
                    return None

                data = response.json()

                if not data:
                    logger.warning(f"No geocoding results for address: {address}")
                    return None

                # Get first result
                result = data[0]
                lat = float(result.get('lat', 0))
                lon = float(result.get('lon', 0))

                logger.info(f"Geocoded '{address}' -> ({lat}, {lon})")
                return (lat, lon)

        except httpx.TimeoutException:
            logger.error(f"Timeout geocoding address: {address}")
            return None
        except httpx.RequestError as e:
            logger.error(f"Request error geocoding '{address}': {str(e)}")
            return None
        except (ValueError, KeyError) as e:
            logger.error(f"Error parsing geocoding result for '{address}': {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error geocoding '{address}': {str(e)}")
            return None

    def _clean_address(self, address: str) -> str:
        """
        Clean and normalize address before geocoding.
        Simplifies verbose Arabic addresses to essential: street + city.
        """
        import re

        # Remove multiple consecutive commas
        address = re.sub(r',\s*,', ',', address)
        address = re.sub(r',+', ',', address)

        # Remove multiple consecutive spaces
        address = re.sub(r'\s+', ' ', address)

        # Remove leading/trailing commas and spaces
        address = address.strip(' ,')

        # Remove leading single letter (like "A, " or "B, ")
        address = re.sub(r'^[A-Za-z]\s*,\s*', '', address)

        # Split into components
        parts = [p.strip() for p in address.split(',') if p.strip()]

        if not parts:
            return address

        # Arabic administrative level keywords to skip
        admin_keywords = ['محافظة', 'منطقة', 'region', 'governorate', 'validation', 'admin']

        # Keep the first part (street) always
        essential = [parts[0]]

        # Find the city part (look for parts that are likely city names, skip admin levels)
        for p in parts[1:]:
            p_lower = p.lower()
            # Skip if contains admin keywords or is just digits (postal code)
            if any(keyword in p_lower for keyword in admin_keywords):
                continue
            if re.match(r'^\d+$', p):
                continue
            # This is likely the city or neighborhood - add it as second part
            essential.append(p)
            break  # Only add one more part

        # Join essential parts
        address = ', '.join(essential)

        # Add Saudi Arabia if not present
        if 'saudi arabia' not in address.lower():
            address = f"{address}, Saudi Arabia"

        # Clean once more
        address = re.sub(r'\s+', ' ', address).strip(' ,')

        return address

    async def reverse_geocode(self, latitude: float, longitude: float) -> Optional[str]:
        """
        Convert coordinates to a human-readable location name.

        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate

        Returns:
            Location name string (e.g., "Riyadh, Saudi Arabia") or None if not found
        """
        try:
            params = {
                "format": "json",
                "lat": str(latitude),
                "lon": str(longitude),
            }

            headers = {
                "User-Agent": self.USER_AGENT,
            }

            logger.info(f"Attempting reverse geocoding for ({latitude}, {longitude})")

            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(self.NOMINATIM_REVERSE_URL, params=params, headers=headers)

                if response.status_code != 200:
                    logger.error(f"Nominatim reverse geocoding error: {response.status_code} for coords ({latitude}, {longitude})")
                    return None

                data = response.json()
                logger.info(f"Reverse geocoding response keys: {list(data.keys()) if data else 'None'}")

                if not data:
                    logger.warning(f"No reverse geocoding results for coords: ({latitude}, {longitude})")
                    return None

                # The response is a single dict (not a list)
                result = data
                location_name = result.get('display_name')
                logger.info(f"Got display_name: {location_name[:100] if location_name else 'None'}")

                if location_name:
                    # Return the full display_name which contains the complete address
                    # This is already well-formatted by Nominatim
                    return location_name

                return None

        except httpx.TimeoutException:
            logger.error(f"Timeout reverse geocoding coords: ({latitude}, {longitude})")
            return None
        except httpx.RequestError as e:
            logger.error(f"Request error reverse geocoding ({latitude}, {longitude}): {str(e)}")
            return None
        except (ValueError, KeyError) as e:
            logger.error(f"Error parsing reverse geocoding result for ({latitude}, {longitude}): {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error reverse geocoding ({latitude}, {longitude}): {str(e)}")
            return None

    async def geocode_washers(self, session: Session) -> int:
        """
        Geocode all washers that don't have coordinates.
        Returns the number of washers updated.
        """
        # Find washers with service_area but no coordinates
        washers = session.exec(
            select(User).where(
                User.role == UserRole.WASHER,
                User.service_area.is_not(None),
                (User.latitude.is_(None) | User.longitude.is_(None))
            )
        ).all()

        updated_count = 0
        for washer in washers:
            coords = await self.geocode_address(washer.service_area)
            if coords:
                washer.latitude = coords[0]
                washer.longitude = coords[1]
                updated_count += 1
                logger.info(f"Updated washer {washer.id} ({washer.full_name}) with coordinates")
            else:
                logger.warning(f"Could not geocode washer {washer.id} service_area: {washer.service_area}")

        session.commit()
        logger.info(f"Geocoded {updated_count} washers")
        return updated_count

    async def geocode_bookings(self, session: Session) -> int:
        """
        Geocode all bookings that don't have coordinates.
        Returns the number of bookings updated.
        """
        bookings = session.exec(
            select(Booking).where(
                Booking.location.is_not(None),
                (Booking.latitude.is_(None) | Booking.longitude.is_(None))
            )
        ).all()

        updated_count = 0
        for booking in bookings:
            coords = await self.geocode_address(booking.location)
            if coords:
                booking.latitude = coords[0]
                booking.longitude = coords[1]
                updated_count += 1
                logger.info(f"Updated booking {booking.id} with coordinates")
            else:
                logger.warning(f"Could not geocode booking {booking.id} location: {booking.location}")

        session.commit()
        logger.info(f"Geocoded {updated_count} bookings")
        return updated_count


async def run_geocoding():
    """Standalone function to run geocoding on all existing data"""
    from src.database import engine

    with Session(engine) as session:
        service = GeocodingService()
        logger.info("Starting geocoding process...")

        washers_updated = await service.geocode_washers(session)
        bookings_updated = await service.geocode_bookings(session)

        logger.info(f"Geocoding complete: {washers_updated} washers, {bookings_updated} bookings updated")
        return washers_updated, bookings_updated


if __name__ == "__main__":
    import asyncio
    logging.basicConfig(level=logging.INFO)
    washers_updated, bookings_updated = asyncio.run(run_geocoding())
    print(f"✓ Geocoded {washers_updated} washers and {bookings_updated} bookings")

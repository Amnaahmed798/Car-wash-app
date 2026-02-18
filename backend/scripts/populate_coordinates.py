#!/usr/bin/env python3
"""
Script to populate latitude and longitude for existing washers and bookings.
This will geocode service_area (for washers) and location (for bookings) fields.
"""

import asyncio
import sys
from pathlib import Path

# Add backend src to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from src.database import engine
from src.services.geocoding_service import GeocodingService
from sqlmodel import Session
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def populate_coordinates():
    """Populate coordinates for all washers and bookings"""
    with Session(engine) as session:
        geocoding_service = GeocodingService()

        logger.info("Starting coordinate population...")
        logger.info("=" * 60)

        # Geocode washers
        logger.info("\n[1/2] Geocoding washers...")
        washers_updated = await geocoding_service.geocode_washers(session)

        # Geocode bookings
        logger.info("\n[2/2] Geocoding bookings...")
        bookings_updated = await geocoding_service.geocode_bookings(session)

        logger.info("=" * 60)
        logger.info(f"✓ Complete! Updated {washers_updated} washers and {bookings_updated} bookings with coordinates.")

        # Show summary
        from sqlmodel import select
        from src.models.auth_models import User, Booking, UserRole

        washers_with_coords = session.exec(
            select(User).where(
                User.role == UserRole.WASHER,
                User.latitude.is_not(None),
                User.longitude.is_not(None)
            )
        ).all()

        washers_without_coords = session.exec(
            select(User).where(
                User.role == UserRole.WASHER,
                (User.latitude.is_(None) | User.longitude.is_(None))
            )
        ).all()

        bookings_with_coords = session.exec(
            select(Booking).where(
                Booking.latitude.is_not(None),
                Booking.longitude.is_not(None)
            )
        ).all()

        bookings_without_coords = session.exec(
            select(Booking).where(
                Booking.latitude.is_(None),
                Booking.longitude.is_(None)
            )
        ).all()

        logger.info(f"\nSummary:")
        logger.info(f"  Washers with coordinates: {len(washers_with_coords)}")
        logger.info(f"  Washers without coordinates: {len(washers_without_coords)}")
        logger.info(f"  Bookings with coordinates: {len(bookings_with_coords)}")
        logger.info(f"  Bookings without coordinates: {len(bookings_without_coords)}")

        if washers_without_coords:
            logger.warning(f"\n⚠ {len(washers_without_coords)} washers still missing coordinates.")
            for washer in washers_without_coords[:5]:  # Show first 5
                logger.warning(f"    - {washer.full_name} (service_area: {washer.service_area})")
            if len(washers_without_coords) > 5:
                logger.warning(f"    ... and {len(washers_without_coords) - 5} more")

        if bookings_without_coords:
            logger.warning(f"\n⚠ {len(bookings_without_coords)} bookings still missing coordinates.")
            for booking in bookings_without_coords[:5]:
                logger.warning(f"    - Booking {booking.id} (location: {booking.location})")
            if len(bookings_without_coords) > 5:
                logger.warning(f"    ... and {len(bookings_without_coords) - 5} more")

        return washers_updated, bookings_updated


if __name__ == "__main__":
    try:
        washers_updated, bookings_updated = asyncio.run(populate_coordinates())
        sys.exit(0)
    except KeyboardInterrupt:
        logger.info("\nInterrupted by user")
        sys.exit(130)
    except Exception as e:
        logger.error(f"\n✗ Error: {str(e)}", exc_info=True)
        sys.exit(1)

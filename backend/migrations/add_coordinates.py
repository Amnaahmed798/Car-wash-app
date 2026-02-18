"""
Migration script to add latitude and longitude columns to users and bookings tables.
Run this script once to add the coordinate fields.
"""

import os
import sys
from pathlib import Path

# Add backend src to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from sqlalchemy import text
from src.database import engine
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def migrate():
    """Add latitude and longitude columns to users and bookings tables"""
    try:
        with engine.begin() as conn:
            # Add columns to users table
            logger.info("Adding latitude and longitude columns to users table...")
            conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS latitude FLOAT"))
            conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS longitude FLOAT"))
            logger.info("✓ Added latitude and longitude to users table")

            # Add columns to bookings table
            logger.info("Adding latitude and longitude columns to bookings table...")
            conn.execute(text("ALTER TABLE bookings ADD COLUMN IF NOT EXISTS latitude FLOAT"))
            conn.execute(text("ALTER TABLE bookings ADD COLUMN IF NOT EXISTS longitude FLOAT"))
            logger.info("✓ Added latitude and longitude to bookings table")

            # Create indexes for better query performance
            logger.info("Creating spatial indexes...")
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_users_lat_lng ON users (latitude, longitude)"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_bookings_lat_lng ON bookings (latitude, longitude)"))
            logger.info("✓ Created spatial indexes")

        logger.info("✓ Migration completed successfully!")
        return True

    except Exception as e:
        logger.error(f"✗ Migration failed: {str(e)}")
        return False


if __name__ == "__main__":
    success = migrate()
    sys.exit(0 if success else 1)

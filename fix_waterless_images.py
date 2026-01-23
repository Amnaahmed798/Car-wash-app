#!/usr/bin/env python3
"""
Script to fix Waterless Wash service image paths in the database
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import select


def fix_waterless_images():
    """Fix Waterless Wash service image paths in the database"""
    print("Fixing Waterless Wash service image paths in the database...")

    with get_session_context() as session:
        # Find all Waterless Wash related services
        waterless_services = session.exec(
            select(Service).where(
                (Service.slug == "basic-standard") |
                (Service.slug == "basic-premium") |
                (Service.slug == "premium-deluxe")
            )
        ).all()

        # Define correct image paths
        image_mapping = {
            "basic-standard": "/images/services/waterless-standard-service.jpg",
            "basic-premium": "/images/services/waterless-premium-service.jpg",
            "premium-deluxe": "/images/services/waterless-deluxe-service.jpg"
        }

        print(f"Found {len(waterless_services)} Waterless Wash services to update:")

        for service in waterless_services:
            if service.slug in image_mapping:
                old_image_path = service.image_path
                new_image_path = image_mapping[service.slug]

                print(f"  Updating {service.name}:")
                print(f"    Old image path: {old_image_path}")
                print(f"    New image path: {new_image_path}")

                service.image_path = new_image_path
                session.add(service)

        # Commit the transaction
        session.commit()

        print(f"\nSuccessfully updated image paths for Waterless Wash services.")


if __name__ == "__main__":
    fix_waterless_images()
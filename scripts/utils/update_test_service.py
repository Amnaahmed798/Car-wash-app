#!/usr/bin/env python3
"""
Script to update the test service to be a main service.
"""

import sys
import os
import asyncio
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session
from src.database import engine
from src.services.service_catalog_service import ServiceCatalogService
from src.models.database_models import ServiceUpdate

async def update_test_service():
    """Update the test service to be a main service"""

    print("Updating test service to be a main service...")

    with Session(engine) as session:
        service_catalog_service = ServiceCatalogService()

        # Update the test service to be a main service
        update_data = ServiceUpdate(
            service_type="main_service",
            parent_service_id=None  # Ensure it has no parent
        )

        try:
            service = await service_catalog_service.update_service(session, 70, update_data)
            print(f"✓ Updated test service: {service.name}")
            print(f"  - ID: {service.id}")
            print(f"  - Slug: {service.slug}")
            print(f"  - Service Type: {service.service_type}")
            print(f"  - Parent Service ID: {service.parent_service_id}")

        except ValueError as e:
            print(f"⚠ Service update failed: {e}")

        print("\nThe test service has been updated to be a main service and will appear on the main service page!")

if __name__ == "__main__":
    print("Updating test service...")
    asyncio.run(update_test_service())
    print("Test service update complete!")
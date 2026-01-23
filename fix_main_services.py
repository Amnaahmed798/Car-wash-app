#!/usr/bin/env python3
"""
Script to fix the service_type for main services to be 'main_service' instead of 'sub_service'.
"""

import sys
import os
import asyncio
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session, select
from src.database import engine
from src.services.service_catalog_service import ServiceCatalogService
from src.models.database_models import Service, ServiceUpdate

async def fix_main_services():
    """Fix the service_type for main services to be 'main_service'"""

    # The main services that should have service_type = 'main_service'
    main_service_slugs = [
        "car-washing",
        "deep-cleaning",
        "gardening",
        "house-cleaning",
        "window-cleaning",
        "waterless-wash"
    ]

    print("Fixing main services to have correct service_type...")

    with Session(engine) as session:
        service_catalog_service = ServiceCatalogService()

        for slug in main_service_slugs:
            # Get the service by slug
            service = await service_catalog_service.get_service_by_slug(session, slug)

            if service:
                print(f"Updating service '{service.name}' (ID: {service.id}) from '{service.service_type}' to 'main_service'")

                # Update the service_type to 'main_service'
                update_data = ServiceUpdate(
                    service_type="main_service"
                )

                updated_service = await service_catalog_service.update_service(session, service.id, update_data)
                print(f"✓ Updated service '{updated_service.name}' to service_type: {updated_service.service_type}")
            else:
                print(f"⚠ Service with slug '{slug}' not found")

        print("\nMain services have been updated to have service_type = 'main_service'")

if __name__ == "__main__":
    print("Fixing main services...")
    asyncio.run(fix_main_services())
    print("Fix complete!")
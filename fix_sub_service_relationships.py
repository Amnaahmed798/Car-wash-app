#!/usr/bin/env python3
"""
Script to fix the parent_service_id for sub-services.
"""

import sys
import os
import asyncio
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session, select
from src.database import engine
from src.services.service_catalog_service import ServiceCatalogService
from src.models.database_models import Service, ServiceUpdate

async def fix_sub_service_relationships():
    """Fix the parent_service_id for sub-services"""

    # Define the mapping of main services to their sub-services
    service_hierarchy = {
        "car-washing": [
            "interior-basic",
            "interior-vacuum",
            "interior-detail",
            "exterior-basic",
            "exterior-wax",
            "exterior-detail"
        ],
        "house-cleaning": [
            "deep-kitchen",
            "deep-bathroom",
            "deep-floor",
            "maintenance-windows",
            "maintenance-dusting",
            "maintenance-organizing"
        ],
        "deep-cleaning": [
            "sanitization-basic",
            "sanitization-disinfection",
            "sanitization-ozone",
            "detailing-scrub",
            "detailing-polish",
            "detailing-steam"
        ],
        "gardening": [
            "landscaping-pruning",
            "landscaping-planting",
            "landscaping-trimming",
            "maintenance-mowing",
            "maintenance-weeding",
            "maintenance-fertilizing"
        ],
        "window-cleaning": [
            "exterior-standard",
            "exterior-pressure",
            "exterior-stain",
            "interior-standard",
            "interior-stain",
            "interior-polish"
        ],
        "waterless-wash": [
            "basic",
            "premium",
            "deluxe"
        ]
    }

    print("Fixing sub-service relationships...")

    with Session(engine) as session:
        service_catalog_service = ServiceCatalogService()

        for main_service_slug, sub_service_slugs in service_hierarchy.items():
            # Get the main service
            main_service = await service_catalog_service.get_service_by_slug(session, main_service_slug)

            if main_service:
                print(f"\nProcessing main service '{main_service.name}' (ID: {main_service.id})")

                for sub_service_slug in sub_service_slugs:
                    # Get the sub-service
                    sub_service = await service_catalog_service.get_service_by_slug(session, sub_service_slug)

                    if sub_service:
                        # Update the sub-service to have the correct parent
                        update_data = ServiceUpdate(
                            parent_service_id=main_service.id
                        )

                        updated_sub_service = await service_catalog_service.update_service(session, sub_service.id, update_data)
                        print(f"  ✓ Updated sub-service '{updated_sub_service.name}' to have parent ID: {main_service.id}")
                    else:
                        print(f"  ⚠ Sub-service with slug '{sub_service_slug}' not found")
            else:
                print(f"⚠ Main service with slug '{main_service_slug}' not found")

        print("\nSub-service relationships have been updated successfully!")

if __name__ == "__main__":
    print("Fixing sub-service relationships...")
    asyncio.run(fix_sub_service_relationships())
    print("Fix complete!")
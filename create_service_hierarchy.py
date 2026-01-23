#!/usr/bin/env python3
"""
Script to update the database services with proper parent-child relationships to match the frontend expectations.
"""

import asyncio
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session, select
from src.database import engine
from src.services.service_catalog_service import ServiceCatalogService
from src.models.database_models import Service, ServiceUpdate

async def create_service_hierarchy():
    """Create proper parent-child relationships for services to match frontend expectations"""

    print("Creating service hierarchy to match frontend expectations...")

    with Session(engine) as session:
        # Get all services
        all_services = session.exec(select(Service)).all()

        print(f"Found {len(all_services)} services in the database:")
        for service in all_services:
            print(f"  - ID: {service.id}, Slug: {service.slug}, Name: {service.name}")

        # Create a mapping of services by slug for easy lookup
        services_by_slug = {service.slug: service for service in all_services}

        # Define the hierarchy structure based on frontend expectations
        # For each main service, we'll need to create sub-services if they don't exist
        hierarchy_structure = {
            "car-washing": [
                {"slug": "interior-basic", "name": "Interior Basic Clean", "description": "Basic interior cleaning", "category": "interior"},
                {"slug": "interior-vacuum", "name": "Interior Vacuum", "description": "Vacuum seats and carpets", "category": "interior"},
                {"slug": "interior-detail", "name": "Interior Detail", "description": "Full interior detailing", "category": "interior"},
                {"slug": "exterior-basic", "name": "Exterior Basic Wash", "description": "Basic exterior wash", "category": "exterior"},
                {"slug": "exterior-wax", "name": "Exterior Wax", "description": "Wax and polish exterior", "category": "exterior"},
                {"slug": "exterior-detail", "name": "Exterior Detail", "description": "Full exterior detailing", "category": "exterior"},
            ],
            "house-cleaning": [
                {"slug": "deep-kitchen", "name": "Kitchen Deep Clean", "description": "Deep clean kitchen area", "category": "cleaning"},
                {"slug": "deep-bathroom", "name": "Bathroom Deep Clean", "description": "Deep clean bathroom", "category": "cleaning"},
                {"slug": "deep-floor", "name": "Floor Cleaning", "description": "Clean and mop floors", "category": "cleaning"},
                {"slug": "maintenance-windows", "name": "Window Cleaning", "description": "Clean windows", "category": "maintenance"},
                {"slug": "maintenance-dusting", "name": "Dusting Service", "description": "Dust furniture and surfaces", "category": "maintenance"},
                {"slug": "maintenance-organizing", "name": "Organizing Service", "description": "Organize and tidy up", "category": "maintenance"},
            ],
            "deep-cleaning": [
                {"slug": "sanitization-basic", "name": "Basic Sanitization", "description": "Basic sanitization service", "category": "sanitization"},
                {"slug": "sanitization-disinfection", "name": "Disinfection Service", "description": "Disinfection with sanitizers", "category": "sanitization"},
                {"slug": "sanitization-ozone", "name": "Ozone Treatment", "description": "Ozone-based sanitization", "category": "sanitization"},
                {"slug": "detailing-scrub", "name": "Scrubbing Detail", "description": "Deep scrubbing service", "category": "detailing"},
                {"slug": "detailing-polish", "name": "Polishing Service", "description": "Surface polishing", "category": "detailing"},
                {"slug": "detailing-steam", "name": "Steam Cleaning", "description": "Steam-based detailing", "category": "detailing"},
            ],
            "gardening": [
                {"slug": "landscaping-pruning", "name": "Pruning Service", "description": "Prune trees and shrubs", "category": "landscaping"},
                {"slug": "landscaping-planting", "name": "Planting Service", "description": "Plant new flowers/trees", "category": "landscaping"},
                {"slug": "landscaping-trimming", "name": "Lawn Trimming", "description": "Trim edges and hedges", "category": "landscaping"},
                {"slug": "maintenance-mowing", "name": "Lawn Mowing", "description": "Mow the lawn", "category": "maintenance"},
                {"slug": "maintenance-weeding", "name": "Weeding Service", "description": "Remove weeds", "category": "maintenance"},
                {"slug": "maintenance-fertilizing", "name": "Fertilizing Service", "description": "Apply fertilizers", "category": "maintenance"},
            ],
            "window-cleaning": [
                {"slug": "exterior-standard", "name": "Exterior Window Clean", "description": "Clean outside of windows", "category": "exterior"},
                {"slug": "exterior-pressure", "name": "Exterior Pressure Clean", "description": "Pressure wash exterior windows", "category": "exterior"},
                {"slug": "exterior-stain", "name": "Exterior Stain Removal", "description": "Remove stains from exterior windows", "category": "exterior"},
                {"slug": "interior-standard", "name": "Interior Window Clean", "description": "Clean inside of windows", "category": "interior"},
                {"slug": "interior-stain", "name": "Interior Stain Removal", "description": "Remove stains from interior windows", "category": "interior"},
                {"slug": "interior-polish", "name": "Interior Polish", "description": "Polish interior window surfaces", "category": "interior"},
            ],
            "waterless-wash": [
                {"slug": "basic", "name": "Basic Service", "description": "Standard service option", "category": "basic"},
                {"slug": "premium", "name": "Premium Service", "description": "Enhanced service option", "category": "premium"},
                {"slug": "deluxe", "name": "Deluxe Service", "description": "Top-tier service option", "category": "deluxe"},
            ]
        }

        # Get the main service IDs
        main_service_ids = {}
        for main_slug in hierarchy_structure.keys():
            if main_slug in services_by_slug:
                main_service_ids[main_slug] = services_by_slug[main_slug].id
                print(f"Main service '{main_slug}' found with ID: {services_by_slug[main_slug].id}")

        print("\nCreating sub-services...")

        # Create sub-services for each main service
        service_catalog_service = ServiceCatalogService()

        for main_slug, sub_services in hierarchy_structure.items():
            if main_slug not in main_service_ids:
                print(f"Warning: Main service '{main_slug}' not found in database")
                continue

            main_service_id = main_service_ids[main_slug]
            print(f"\nCreating sub-services for '{main_slug}' (ID: {main_service_id}):")

            for sub_service_data in sub_services:
                # Check if sub-service already exists
                existing_sub = session.exec(
                    select(Service).where(Service.slug == sub_service_data["slug"])
                ).first()

                if existing_sub:
                    print(f"  - Sub-service '{sub_service_data['slug']}' already exists, updating parent relationship")
                    # Update the existing sub-service to have the correct parent
                    update_data = ServiceUpdate(
                        parent_service_id=main_service_id
                    )
                    await service_catalog_service.update_service(session, existing_sub.id, update_data)
                else:
                    # Create new sub-service
                    from src.models.database_models import ServiceCreate
                    sub_service_create = ServiceCreate(
                        slug=sub_service_data["slug"],
                        name=sub_service_data["name"],
                        description=sub_service_data["description"],
                        category=sub_service_data["category"],
                        icon="",  # Will be set by frontend
                        is_active=True,
                        parent_service_id=main_service_id,  # This is the key - set the parent relationship
                        service_type="sub_service"  # Mark as sub-service
                    )

                    try:
                        new_sub_service = await service_catalog_service.create_service(session, sub_service_create)
                        print(f"  - Created sub-service: {sub_service_data['name']} (ID: {new_sub_service.id})")
                    except ValueError as e:
                        print(f"  - Error creating sub-service {sub_service_data['name']}: {e}")

        print("\nService hierarchy creation complete!")
        print("The frontend should now be able to fetch hierarchical service data properly.")


if __name__ == "__main__":
    print("Creating service hierarchy to match frontend expectations...")
    asyncio.run(create_service_hierarchy())
    print("Hierarchy creation complete!")
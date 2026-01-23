#!/usr/bin/env python3
"""
Script to set up the proper service hierarchy with main services, head categories, and sub categories
to match the structure expected by the services pages.
"""

import sys
import os
from datetime import datetime

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import Session, select

def setup_hierarchical_services():
    """Set up the proper three-tier service hierarchy: Main Service -> Head Categories -> Sub Categories"""

    print("Setting up proper hierarchical services...")

    with get_session_context() as session:
        # Get all existing services
        all_services_result = session.exec(select(Service))
        existing_services = all_services_result.all()

        print(f"Found {len(existing_services)} services in the database:")
        for service in existing_services:
            print(f"  - ID: {service.id}, Slug: {service.slug}, Name: {service.name}, Type: {service.service_type}")

        # Create a mapping of existing services by slug
        services_by_slug = {service.slug: service for service in existing_services}

        # Define the proper hierarchy structure as expected by the services page
        hierarchy_structure = {
            "car-washing": {
                "name": "Car Washing",
                "head_categories": {
                    "interior-services-category": {
                        "name": "Interior Services",
                        "sub_categories": [
                            "interior-basic",
                            "interior-vacuum",
                            "interior-detail"
                        ]
                    },
                    "exterior-services-category": {
                        "name": "Exterior Services",
                        "sub_categories": [
                            "exterior-basic",
                            "exterior-wax",
                            "exterior-detail"
                        ]
                    }
                }
            },
            "house-cleaning": {
                "name": "House Cleaning",
                "head_categories": {
                    "deep-cleaning-category": {
                        "name": "Deep Cleaning",
                        "sub_categories": [
                            "deep-kitchen",
                            "deep-bathroom",
                            "deep-floor"
                        ]
                    },
                    "home-care-category": {
                        "name": "Home Care",
                        "sub_categories": [
                            "maintenance-windows",
                            "maintenance-dusting",
                            "maintenance-organizing"
                        ]
                    }
                }
            },
            "deep-cleaning": {
                "name": "Deep Cleaning",
                "head_categories": {
                    "sanitization-category": {
                        "name": "Sanitization",
                        "sub_categories": [
                            "sanitization-basic",
                            "sanitization-disinfection",
                            "sanitization-ozone"
                        ]
                    },
                    "detailing-category": {
                        "name": "Detailing",
                        "sub_categories": [
                            "detailing-scrub",
                            "detailing-polish",
                            "detailing-steam"
                        ]
                    }
                }
            },
            "gardening": {
                "name": "Gardening",
                "head_categories": {
                    "landscaping-category": {
                        "name": "Landscaping",
                        "sub_categories": [
                            "landscaping-pruning",
                            "landscaping-planting",
                            "landscaping-trimming"
                        ]
                    },
                    "maintenance-category": {
                        "name": "Maintenance",
                        "sub_categories": [
                            "maintenance-mowing",
                            "maintenance-weeding",
                            "maintenance-fertilizing"
                        ]
                    }
                }
            },
            "window-cleaning": {
                "name": "Window Cleaning",
                "head_categories": {
                    "exterior-windows-category": {
                        "name": "Exterior Windows",
                        "sub_categories": [
                            "exterior-standard",
                            "exterior-pressure",
                            "exterior-stain"
                        ]
                    },
                    "interior-windows-category": {
                        "name": "Interior Windows",
                        "sub_categories": [
                            "interior-standard",
                            "interior-stain",
                            "interior-polish"
                        ]
                    }
                }
            },
            "waterless-wash": {
                "name": "Waterless Wash",
                "head_categories": {
                    "basic-options-category": {
                        "name": "Basic Options",
                        "sub_categories": [
                            "basic-standard",
                            "basic-premium"
                        ]
                    },
                    "premium-options-category": {
                        "name": "Premium Options",
                        "sub_categories": [
                            "premium-deluxe"
                        ]
                    }
                }
            }
        }

        # Identify services that should be main services based on their names
        main_service_slugs = list(hierarchy_structure.keys())

        # Update services to be main services
        for main_service_slug in main_service_slugs:
            if main_service_slug in services_by_slug:
                main_service = services_by_slug[main_service_slug]
                main_service.service_type = "main_service"
                main_service.parent_service_id = None  # Main services have no parent
                session.add(main_service)
                print(f"Updated main service: {main_service.name} (ID: {main_service.id})")
            else:
                print(f"Warning: Main service '{main_service_slug}' not found in database")

        # Identify and categorize head categories and sub categories
        # Based on the naming patterns we can infer the hierarchy

        # Define known head categories slugs and their mappings
        # Note: We need to map the existing slugs to the expected hierarchy structure
        head_category_mappings = {
            "interior-services": ("car-washing", "Interior Services"),
            "exterior-services": ("car-washing", "Exterior Services"),
            # Add other mappings if they exist in the database
        }

        # Update head categories that exist in the database
        for head_cat_slug, (parent_main_slug, expected_name) in head_category_mappings.items():
            if head_cat_slug in services_by_slug:
                head_category = services_by_slug[head_cat_slug]

                # Update the name if it's different
                if head_category.name != expected_name:
                    head_category.name = expected_name

                head_category.service_type = "head_category"

                # Set parent to the corresponding main service
                if parent_main_slug in services_by_slug:
                    parent_main_service = services_by_slug[parent_main_slug]
                    head_category.parent_service_id = parent_main_service.id
                    print(f"Updated head category: {head_category.name} (ID: {head_category.id}) -> Parent: {parent_main_service.name} (ID: {parent_main_service.id})")
                else:
                    print(f"Warning: Parent main service '{parent_main_slug}' not found for head category '{head_cat_slug}'")

                session.add(head_category)

        # Define mappings for sub categories based on actual existing services
        # Map services to their proper head categories based on logical groupings
        sub_category_mappings = {
            # Car Washing -> Interior Services
            "interior-basic": ("interior-services", "Interior Basic Clean"),
            "interior-vacuum": ("interior-services", "Interior Vacuum"),
            "interior-detail": ("interior-services", "Interior Detail"),

            # Car Washing -> Exterior Services
            "exterior-basic": ("exterior-services", "Exterior Basic Wash"),
            "exterior-wax": ("exterior-services", "Wax & Polish"),
            "exterior-detail": ("exterior-services", "Full Exterior Detail"),

            # Add other mappings as needed
        }

        # Update sub categories that exist in the database
        for sub_cat_slug, (parent_head_slug, expected_name) in sub_category_mappings.items():
            if sub_cat_slug in services_by_slug:
                sub_category = services_by_slug[sub_cat_slug]

                # Update the name if it's different
                if sub_category.name != expected_name:
                    sub_category.name = expected_name

                sub_category.service_type = "sub_category"

                # Set parent to the corresponding head category
                if parent_head_slug in services_by_slug:
                    parent_head_category = services_by_slug[parent_head_slug]
                    sub_category.parent_service_id = parent_head_category.id
                    print(f"Updated sub category: {sub_category.name} (ID: {sub_category.id}) -> Parent: {parent_head_category.name} (ID: {parent_head_category.id})")
                else:
                    print(f"Warning: Parent head category '{parent_head_slug}' not found for sub category '{sub_cat_slug}'")

                session.add(sub_category)

        # Commit all changes
        session.commit()

        print("\nHierarchical services setup complete!")

        # Verify the hierarchy
        print("\nVerifying the created hierarchy:")
        all_services_result = session.exec(select(Service))
        all_services_list = all_services_result.all()

        # Group services by type
        main_services = [s for s in all_services_list if s.service_type == "main_service"]
        head_categories = [s for s in all_services_list if s.service_type == "head_category"]
        sub_categories = [s for s in all_services_list if s.service_type == "sub_category"]
        sub_services = [s for s in all_services_list if s.service_type == "sub_service"]

        print(f"Main Services: {len(main_services)}")
        print(f"Head Categories: {len(head_categories)}")
        print(f"Sub Categories: {len(sub_categories)}")
        print(f"Remaining Sub Services: {len(sub_services)}")

        # Show some examples
        print(f"\nSample Main Services:")
        for ms in main_services[:3]:
            print(f"  - {ms.name} (ID: {ms.id})")

        print(f"\nSample Head Categories:")
        for hc in head_categories[:3]:
            parent_name = "None"
            if hc.parent_service_id:
                parent_service = next((s for s in all_services_list if s.id == hc.parent_service_id), None)
                parent_name = parent_service.name if parent_service else "Unknown"
            print(f"  - {hc.name} (ID: {hc.id}) -> Parent: {parent_name}")

        print(f"\nSample Sub Categories:")
        for sc in sub_categories[:3]:
            parent_name = "None"
            if sc.parent_service_id:
                parent_service = next((s for s in all_services_list if s.id == sc.parent_service_id), None)
                parent_name = parent_service.name if parent_service else "Unknown"
            print(f"  - {sc.name} (ID: {sc.id}) -> Parent: {parent_name}")

if __name__ == "__main__":
    setup_hierarchical_services()
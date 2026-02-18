#!/usr/bin/env python3
"""
Script to set up the proper service hierarchy while preserving original service structure for view detail page
"""

import sys
import os
from datetime import datetime

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import Session, select

def setup_hierarchical_services_preserving_details():
    """Set up hierarchical services while preserving original service details for view detail page"""

    print("Setting up hierarchical services while preserving original details...")

    with get_session_context() as session:
        # Get all existing services
        all_services_result = session.exec(select(Service))
        existing_services = all_services_result.all()

        print(f"Found {len(existing_services)} services in the database:")
        for service in existing_services:
            print(f"  - ID: {service.id}, Slug: {service.slug}, Name: {service.name}, Type: {service.service_type}")

        # Create a mapping of existing services by slug
        services_by_slug = {service.slug: service for service in existing_services}

        # Store original details for services that will be modified
        original_details = {}
        for service in existing_services:
            original_details[service.slug] = {
                'name': service.name,
                'description': service.description,
                'detailed_description': service.detailed_description,
                'category': service.category,
                'icon': service.icon,
                'image_path': service.image_path
            }

        # Define main services that should remain as main services
        main_service_slugs = [
            "car-washing", "house-cleaning", "deep-cleaning",
            "gardening", "window-cleaning", "waterless-wash"
        ]

        # Update main services, preserving original details
        for main_service_slug in main_service_slugs:
            if main_service_slug in services_by_slug:
                main_service = services_by_slug[main_service_slug]

                # Preserve original details
                original_detail = original_details[main_service_slug]
                main_service.name = original_detail['name']
                main_service.description = original_detail['description']
                main_service.detailed_description = original_detail['detailed_description']
                main_service.category = original_detail['category']
                main_service.icon = original_detail['icon']
                main_service.image_path = original_detail['image_path']

                main_service.service_type = "main_service"
                main_service.parent_service_id = None  # Main services have no parent

                print(f"Updated main service: {main_service.name} (ID: {main_service.id})")
            else:
                print(f"Warning: Main service '{main_service_slug}' not found in database")

        # Define head category mappings
        head_category_mappings = {
            # Car Washing
            "interior-services": ("car-washing", "Interior Services"),
            "exterior-services": ("car-washing", "Exterior Services"),

            # House Cleaning
            "deep-cleaning-category": ("house-cleaning", "Deep Cleaning"),
            "home-care-category": ("house-cleaning", "Home Care"),

            # Deep Cleaning
            "sanitization-category": ("deep-cleaning", "Sanitization"),
            "detailing-category": ("deep-cleaning", "Detailing"),

            # Gardening
            "landscaping-category": ("gardening", "Landscaping"),
            "maintenance-category": ("gardening", "Maintenance"),

            # Window Cleaning
            "exterior-windows-category": ("window-cleaning", "Exterior Windows"),
            "interior-windows-category": ("window-cleaning", "Interior Windows"),

            # Waterless Wash
            "basic-options-category": ("waterless-wash", "Basic Options"),
            "premium-options-category": ("waterless-wash", "Premium Options"),
        }

        # Process head categories - create if they don't exist, update if they do
        head_categories_by_slug = {}
        for head_cat_slug, (parent_main_slug, expected_name) in head_category_mappings.items():
            if head_cat_slug in services_by_slug:
                # Update existing head category, preserving original details
                head_category = services_by_slug[head_cat_slug]

                # Preserve original details where available
                if head_cat_slug in original_details:
                    original_detail = original_details[head_cat_slug]
                    head_category.name = original_detail['name']
                    head_category.description = original_detail['description']
                    head_category.detailed_description = original_detail['detailed_description']
                    head_category.category = original_detail['category']
                    head_category.icon = original_detail['icon']
                    head_category.image_path = original_detail['image_path']

                head_category.service_type = "head_category"

                # Set parent to the corresponding main service
                if parent_main_slug in services_by_slug:
                    parent_main_service = services_by_slug[parent_main_slug]
                    head_category.parent_service_id = parent_main_service.id
                    print(f"Updated head category: {head_category.name} (ID: {head_category.id}) -> Parent: {parent_main_service.name} (ID: {parent_main_service.id})")
                else:
                    print(f"Warning: Parent main service '{parent_main_slug}' not found for head category '{head_cat_slug}'")

                session.add(head_category)
                head_categories_by_slug[head_cat_slug] = head_category
            else:
                # Create new head category
                if parent_main_slug in services_by_slug:
                    parent_main_service = services_by_slug[parent_main_slug]

                    new_head_category = Service(
                        slug=head_cat_slug,
                        name=expected_name,
                        description=f"{expected_name} for {parent_main_service.name}",
                        category=parent_main_service.category,
                        icon="Folder",
                        is_active=True,
                        parent_service_id=parent_main_service.id,
                        service_type="head_category",
                        sort_order=0,
                        detailed_description=f"Detailed description for {expected_name}. This category includes various {expected_name.lower()} services for {parent_main_service.name.lower()}."
                    )

                    session.add(new_head_category)
                    session.commit()  # Commit to get the ID
                    session.refresh(new_head_category)  # Refresh to get the ID

                    print(f"Created head category: {new_head_category.name} (ID: {new_head_category.id}) -> Parent: {parent_main_service.name} (ID: {parent_main_service.id})")

                    head_categories_by_slug[head_cat_slug] = new_head_category
                    services_by_slug[head_cat_slug] = new_head_category  # Add to our mapping
                else:
                    print(f"Warning: Cannot create head category '{head_cat_slug}' - parent main service '{parent_main_slug}' not found")

        # Define sub category mappings
        sub_category_mappings = {
            # Car Washing -> Interior Services
            "interior-basic": ("interior-services", "Interior Basic Clean"),
            "interior-vacuum": ("interior-services", "Interior Vacuum"),
            "interior-detail": ("interior-services", "Interior Detail"),

            # Car Washing -> Exterior Services
            "exterior-basic": ("exterior-services", "Exterior Basic Wash"),
            "exterior-wax": ("exterior-services", "Wax & Polish"),
            "exterior-detail": ("exterior-services", "Full Exterior Detail"),

            # House Cleaning -> Deep Cleaning
            "deep-kitchen": ("deep-cleaning-category", "Kitchen Deep Clean"),
            "deep-bathroom": ("deep-cleaning-category", "Bathroom Deep Clean"),
            "deep-floor": ("deep-cleaning-category", "Floor Cleaning"),

            # House Cleaning -> Home Care
            "maintenance-windows": ("home-care-category", "Window Cleaning"),
            "maintenance-dusting": ("home-care-category", "Dusting Service"),
            "maintenance-organizing": ("home-care-category", "Organizing Service"),

            # Deep Cleaning -> Sanitization
            "sanitization-basic": ("sanitization-category", "Basic Sanitization"),
            "sanitization-disinfection": ("sanitization-category", "Disinfection Service"),
            "sanitization-ozone": ("sanitization-category", "Ozone Treatment"),

            # Deep Cleaning -> Detailing
            "detailing-scrub": ("detailing-category", "Scrubbing Service"),
            "detailing-polish": ("detailing-category", "Polishing Service"),
            "detailing-steam": ("detailing-category", "Steam Cleaning"),

            # Gardening -> Landscaping
            "landscaping-pruning": ("landscaping-category", "Pruning Service"),
            "landscaping-planting": ("landscaping-category", "Planting Service"),
            "landscaping-trimming": ("landscaping-category", "Lawn Trimming"),

            # Gardening -> Maintenance
            "maintenance-mowing": ("maintenance-category", "Lawn Mowing"),
            "maintenance-weeding": ("maintenance-category", "Weeding Service"),
            "maintenance-fertilizing": ("maintenance-category", "Fertilizing Service"),

            # Window Cleaning -> Exterior Windows
            "exterior-standard": ("exterior-windows-category", "Standard Exterior Cleaning"),
            "exterior-pressure": ("exterior-windows-category", "Pressure Washing Windows"),
            "exterior-stain": ("exterior-windows-category", "Stain Removal"),

            # Window Cleaning -> Interior Windows
            "interior-standard": ("interior-windows-category", "Interior Standard Cleaning"),
            "interior-stain": ("interior-windows-category", "Interior Stain Treatment"),
            "interior-polish": ("interior-windows-category", "Glass Polish"),

            # Waterless Wash -> Basic Options
            "basic-standard": ("basic-options-category", "Standard Waterless Wash"),
            "basic-premium": ("basic-options-category", "Premium Waterless Detail"),

            # Waterless Wash -> Premium Options
            "premium-deluxe": ("premium-options-category", "Deluxe Protection Package"),
        }

        # Update sub categories, preserving original details
        for sub_cat_slug, (parent_head_slug, expected_name) in sub_category_mappings.items():
            if sub_cat_slug in services_by_slug:
                sub_category = services_by_slug[sub_cat_slug]

                # Preserve original details where available
                if sub_cat_slug in original_details:
                    original_detail = original_details[sub_cat_slug]
                    sub_category.name = original_detail['name']
                    sub_category.description = original_detail['description']
                    sub_category.detailed_description = original_detail['detailed_description']
                    sub_category.category = original_detail['category']
                    sub_category.icon = original_detail['icon']
                    sub_category.image_path = original_detail['image_path']

                sub_category.service_type = "sub_category"

                # Set parent to the corresponding head category
                if parent_head_slug in head_categories_by_slug:
                    parent_head_category = head_categories_by_slug[parent_head_slug]
                    sub_category.parent_service_id = parent_head_category.id
                    print(f"Updated sub category: {sub_category.name} (ID: {sub_category.id}) -> Parent: {parent_head_category.name} (ID: {parent_head_category.id})")
                else:
                    print(f"Warning: Parent head category '{parent_head_slug}' not found for sub category '{sub_cat_slug}'")

                session.add(sub_category)

        # Commit all changes
        session.commit()

        print("\nHierarchical services setup complete with preserved original details!")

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

        # Show the complete hierarchy
        print(f"\nComplete Hierarchy:")
        for main_service in main_services:
            print(f"  └── {main_service.name} (ID: {main_service.id})")

            # Find head categories that belong to this main service
            main_head_categories = [hc for hc in head_categories if hc.parent_service_id == main_service.id]
            for head_cat in main_head_categories:
                print(f"      └── {head_cat.name} (ID: {head_cat.id})")

                # Find sub categories that belong to this head category
                head_sub_categories = [sc for sc in sub_categories if sc.parent_service_id == head_cat.id]
                for sub_cat in head_sub_categories:
                    print(f"          └── {sub_cat.name} (ID: {sub_cat.id})")

if __name__ == "__main__":
    setup_hierarchical_services_preserving_details()
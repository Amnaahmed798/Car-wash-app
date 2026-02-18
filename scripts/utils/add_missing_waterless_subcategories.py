#!/usr/bin/env python3
"""
Script to add missing Waterless Wash sub categories to the database
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import select


def add_missing_waterless_subcategories():
    """Add missing Waterless Wash sub categories to the database"""
    print("Adding missing Waterless Wash sub categories to the database...")

    with get_session_context() as session:
        # Get Waterless Wash main service
        waterless_wash_main = session.exec(
            select(Service).where(Service.slug == "waterless-wash")
        ).first()

        if not waterless_wash_main:
            print("Waterless Wash main service not found!")
            return

        print(f"Found main service: {waterless_wash_main.name} (ID: {waterless_wash_main.id})")

        # Get the head categories under Waterless Wash
        basic_options = session.exec(
            select(Service).where(Service.slug == "basic-options-category")
        ).first()

        premium_options = session.exec(
            select(Service).where(Service.slug == "premium-options-category")
        ).first()

        if not basic_options:
            print("Basic Options head category not found!")
            return

        if not premium_options:
            print("Premium Options head category not found!")
            return

        print(f"Found head categories: {basic_options.name} (ID: {basic_options.id}), {premium_options.name} (ID: {premium_options.id})")

        # Check if the sub categories already exist
        existing_subcats = session.exec(
            select(Service).where(
                (Service.parent_service_id == basic_options.id) |
                (Service.parent_service_id == premium_options.id)
            )
        ).all()

        if existing_subcats:
            print("Existing sub categories found:")
            for subcat in existing_subcats:
                print(f"  - {subcat.name} (ID: {subcat.id})")
        else:
            print("No sub categories found under Waterless Wash head categories. Adding them...")

        # Define the missing sub categories for Waterless Wash
        waterless_subcategories = [
            {
                "name": "Standard Waterless Wash",
                "slug": "basic-standard",
                "description": "Standard waterless cleaning using biodegradable formulas that lift dirt and grime without scratching surfaces. Eco-friendly option.",
                "category": "basic",
                "icon": "Drop",
                "parent_id": basic_options.id,
                "detailed_description": "Our standard waterless wash service uses eco-friendly, biodegradable cleaning solutions that safely remove dirt and grime without scratching your vehicle's surface. This environmentally conscious option requires no water and provides excellent cleaning results."
            },
            {
                "name": "Premium Waterless Detail",
                "slug": "basic-premium",
                "description": "Premium waterless detailing with additional care for wheels, trim, and interior surfaces. Includes protective coating application.",
                "category": "basic",
                "icon": "Star",
                "parent_id": basic_options.id,
                "detailed_description": "Our premium waterless detailing service includes everything in the standard wash plus additional attention to wheels, trim, and interior surfaces. Features protective coating application to maintain your vehicle's appearance longer."
            },
            {
                "name": "Deluxe Protection Package",
                "slug": "premium-deluxe",
                "description": "Complete protection package with waterless wash, ceramic coating, and interior treatment. Long-lasting protection and shine.",
                "category": "premium",
                "icon": "Diamond",
                "parent_id": premium_options.id,
                "detailed_description": "Our most comprehensive waterless service featuring complete exterior wash, professional ceramic coating application, and thorough interior treatment. Provides long-lasting protection and exceptional shine for discerning customers."
            }
        ]

        # Add the missing sub categories
        for subcat_data in waterless_subcategories:
            # Check if this specific sub category already exists
            existing = session.exec(
                select(Service).where(Service.slug == subcat_data["slug"])
            ).first()

            if existing:
                print(f"Sub category '{subcat_data['name']}' already exists (ID: {existing.id}). Skipping.")
                continue

            # Create new sub category
            new_subcat = Service(
                name=subcat_data["name"],
                slug=subcat_data["slug"],
                description=subcat_data["description"],
                category=subcat_data["category"],
                icon=subcat_data["icon"],
                parent_service_id=subcat_data["parent_id"],
                service_type="sub_category",  # Changed from sub_service to sub_category
                detailed_description=subcat_data["detailed_description"],
                is_active=True,
                image_path=f"/images/services/{subcat_data['slug'].replace('-', '-')}-service.jpg"
            )

            session.add(new_subcat)
            print(f"Added sub category: {subcat_data['name']} (Parent: {subcat_data['parent_id']})")

        # Commit the transaction
        session.commit()

        print(f"\nCompleted adding missing Waterless Wash sub categories.")


if __name__ == "__main__":
    add_missing_waterless_subcategories()
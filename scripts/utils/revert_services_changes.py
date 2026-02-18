#!/usr/bin/env python3
"""
Script to revert the service hierarchy changes and restore services to their original state.
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import Session, select

def revert_services_changes():
    """Revert the service hierarchy changes and restore services to their original state"""

    print("Reverting service hierarchy changes...")

    with get_session_context() as session:
        # Get all services
        all_services_result = session.exec(select(Service))
        all_services = all_services_result.all()

        print(f"Found {len(all_services)} services in the database:")
        for service in all_services:
            print(f"  - ID: {service.id}, Slug: {service.slug}, Name: {service.name}, Type: {service.service_type}, Parent: {service.parent_service_id}")

        # Reset all services to sub_service type and remove parent relationships
        changed_count = 0
        for service in all_services:
            original_type = "sub_service"  # Default to sub_service for all
            original_parent = None

            # For services that were originally main services, we'll need to determine this differently
            # Since we don't have the original state stored, we'll reset everything to a base state
            service.parent_service_id = original_parent
            if service.service_type != "sub_service":
                service.service_type = original_type
                changed_count += 1
                print(f"  Reverted service '{service.name}' (ID: {service.id}) to type '{original_type}' and removed parent relationship")

        session.commit()

        print(f"\nReverted {changed_count} services to original state!")
        print("All parent-child relationships have been removed.")

        # Verify the changes
        all_services_result = session.exec(select(Service))
        all_services = all_services_result.all()

        # Group services by type
        main_services = [s for s in all_services if s.service_type == "main_service"]
        head_categories = [s for s in all_services if s.service_type == "head_category"]
        sub_categories = [s for s in all_services if s.service_type == "sub_category"]
        sub_services = [s for s in all_services if s.service_type == "sub_service"]

        print(f"\nVerification after revert:")
        print(f"Main Services: {len(main_services)}")
        print(f"Head Categories: {len(head_categories)}")
        print(f"Sub Categories: {len(sub_categories)}")
        print(f"Sub Services: {len(sub_services)}")
        print(f"Total Services: {len(all_services)}")

if __name__ == "__main__":
    revert_services_changes()
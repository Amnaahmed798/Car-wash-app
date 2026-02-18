#!/usr/bin/env python3
"""
Script to revert service hierarchy and restore original service structure for view detail page
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import Session, select

def restore_original_services():
    """Restore services to their original structure for view detail page compatibility"""

    print("Restoring original service structure for view detail page...")

    with get_session_context() as session:
        # Get all services
        all_services_result = session.exec(select(Service))
        all_services = all_services_result.all()

        print(f"Found {len(all_services)} services in the database:")
        for service in all_services:
            print(f"  - ID: {service.id}, Slug: {service.slug}, Name: {service.name}, Type: {service.service_type}")

        # Restore all services to sub_service type and reset their relationships
        # This will restore the original flat structure that works with the view detail page
        for service in all_services:
            # Reset to original service type (sub_service)
            service.service_type = "sub_service"

            # Remove parent relationships
            service.parent_service_id = None

            # Reset category to something generic if needed
            if service.category in ["car-washing", "house-cleaning", "deep-cleaning",
                                   "gardening", "window-cleaning", "waterless-wash"]:
                service.category = "general"

            print(f"Reset service: {service.name} (ID: {service.id}) to sub_service type with no parent")

        session.commit()

        print(f"\nRestored {len(all_services)} services to original flat structure!")
        print("All services are now sub_service type with no hierarchical relationships.")
        print("This should restore compatibility with the original view detail page.")

        # Verify the changes
        all_services_result = session.exec(select(Service))
        all_services = all_services_result.all()

        # Count services by type
        sub_services = [s for s in all_services if s.service_type == "sub_service"]

        print(f"\nVerification after restore:")
        print(f"Sub Services (flat structure): {len(sub_services)}")
        print(f"Total Services: {len(all_services)}")

if __name__ == "__main__":
    restore_original_services()
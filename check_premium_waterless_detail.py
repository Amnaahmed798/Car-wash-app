#!/usr/bin/env python3
"""
Script to check the Premium Waterless Detail service details in the database
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import select


def check_premium_waterless_detail():
    """Check the Premium Waterless Detail service details in the database"""
    print("Checking Premium Waterless Detail service details...")

    with get_session_context() as session:
        # Find the Premium Waterless Detail service
        service = session.exec(
            select(Service).where(Service.slug == "basic-premium")
        ).first()

        if not service:
            print("Premium Waterless Detail service not found!")
            return

        print(f"Service found: {service.name} (ID: {service.id})")
        print(f"Slug: {service.slug}")
        print(f"Image path: {service.image_path}")
        print(f"Description: {service.description}")
        print(f"Detailed description: {service.detailed_description}")
        print(f"Category: {service.category}")
        print(f"Icon: {service.icon}")
        print(f"Service type: {service.service_type}")
        print(f"Parent service ID: {service.parent_service_id}")
        print(f"Is active: {service.is_active}")


if __name__ == "__main__":
    check_premium_waterless_detail()
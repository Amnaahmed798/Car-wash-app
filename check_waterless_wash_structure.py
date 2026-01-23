#!/usr/bin/env python3
"""
Script to check for Waterless Wash sub categories specifically
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import select


def check_waterless_wash_structure():
    """Check the Waterless Wash service structure"""
    print("Checking Waterless Wash service structure...")

    with get_session_context() as session:
        # Get Waterless Wash main service
        waterless_wash_main = session.exec(
            select(Service).where(Service.slug == "waterless-wash")
        ).first()

        if not waterless_wash_main:
            print("Waterless Wash main service not found!")
            return

        print(f"Main Service: ID {waterless_wash_main.id}, Name: {waterless_wash_main.name}")

        # Get head categories under Waterless Wash
        head_categories = session.exec(
            select(Service).where(Service.parent_service_id == waterless_wash_main.id)
        ).all()

        print(f"\nHead Categories under Waterless Wash ({len(head_categories)}):")
        for head_cat in head_categories:
            print(f"  ID: {head_cat.id}, Name: {head_cat.name}, Slug: {head_cat.slug}")

            # Check for sub categories under this head category
            sub_categories = session.exec(
                select(Service).where(Service.parent_service_id == head_cat.id)
            ).all()

            print(f"    Sub Categories under '{head_cat.name}' ({len(sub_categories)}):")
            for sub_cat in sub_categories:
                print(f"      ID: {sub_cat.id}, Name: {sub_cat.name}, Slug: {sub_cat.slug}")


if __name__ == "__main__":
    check_waterless_wash_structure()
#!/usr/bin/env python3
"""
Script to check what services are currently in the database and their hierarchy.
"""

import sys
import os
import asyncio
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session, select
from src.database import engine
from src.models.database_models import Service

async def check_services():
    """Check services in the database"""

    print("Checking services in the database...")

    with Session(engine) as session:
        # Get all services
        all_services = session.exec(select(Service)).all()

        print(f"\nFound {len(all_services)} services in the database:")
        print("="*60)

        # Group services by parent
        main_services = []
        sub_services_by_parent = {}

        for service in all_services:
            if service.parent_service_id is None:
                main_services.append(service)
            else:
                if service.parent_service_id not in sub_services_by_parent:
                    sub_services_by_parent[service.parent_service_id] = []
                sub_services_by_parent[service.parent_service_id].append(service)

        # Print main services and their sub-services
        for main_service in main_services:
            print(f"\n>Main Service: {main_service.name} (ID: {main_service.id}, Type: {main_service.service_type})")
            print(f"  Slug: {main_service.slug}")
            print(f"  Description: {main_service.description}")

            if main_service.id in sub_services_by_parent:
                print(f"  Sub-services ({len(sub_services_by_parent[main_service.id])}):")
                for sub_service in sub_services_by_parent[main_service.id]:
                    print(f"    - {sub_service.name} (ID: {sub_service.id}, Type: {sub_service.service_type})")
                    print(f"      Slug: {sub_service.slug}")
            else:
                print(f"  Sub-services: None")

        print(f"\nTotal main services: {len(main_services)}")
        print(f"Total sub-services: {len(all_services) - len(main_services)}")

if __name__ == "__main__":
    print("Checking services in database...")
    asyncio.run(check_services())
    print("Service check complete!")
#!/usr/bin/env python3
"""
Final verification script to check all service image paths match actual files
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import Session, select

def final_image_verification():
    """Final verification that all service image paths match actual files"""

    print("Final verification of service image paths...")

    with get_session_context() as session:
        # Get all existing services with image paths
        all_services_result = session.exec(select(Service))
        existing_services = all_services_result.all()

        services_with_images = [s for s in existing_services if s.image_path]

        print(f"Checking {len(services_with_images)} services with image paths:")

        # Get all actual image files in the services directory
        services_dir = os.path.join('frontend', 'public', 'images', 'services')
        if os.path.exists(services_dir):
            actual_files = set(os.listdir(services_dir))
            print(f"Found {len(actual_files)} actual image files in directory")
        else:
            print(f"Directory {services_dir} does not exist!")
            return

        correct_count = 0
        missing_count = 0
        error_count = 0

        for service in services_with_images:
            # Check if the image file exists in the public directory
            file_path = os.path.join('frontend', 'public', service.image_path.lstrip('/'))

            if os.path.exists(file_path):
                print(f"  ✅ {service.name} (ID: {service.id}): {service.image_path} - EXISTS")
                correct_count += 1
            else:
                print(f"  ❌ {service.name} (ID: {service.id}): {service.image_path} - MISSING")

                # Try to find similar named files
                filename = os.path.basename(service.image_path)
                base_name = filename.rsplit('.', 1)[0]  # Remove extension

                similar_files = [f for f in actual_files if base_name in f or f.startswith(base_name)]
                if similar_files:
                    print(f"      Similar files found: {similar_files}")

                missing_count += 1

        print(f"\nFinal Summary:")
        print(f"  Correct paths: {correct_count}")
        print(f"  Missing paths: {missing_count}")
        print(f"  Total services with images: {len(services_with_images)}")

        if missing_count == 0:
            print(f"\n🎉 All service images have correct paths and files exist!")
        else:
            print(f"\n⚠️  {missing_count} services have missing image files. These need to be addressed.")

        # Specifically check for the bathroom service
        bathroom_service = next((s for s in services_with_images if s.id == 29), None)
        if bathroom_service:
            print(f"\nBathroom Deep Clean (ID: 29) check:")
            print(f"  Image path: {bathroom_service.image_path}")
            file_path = os.path.join('frontend', 'public', bathroom_service.image_path.lstrip('/'))
            exists = os.path.exists(file_path)
            print(f"  File exists: {exists}")
            print(f"  Expected file path: {file_path}")

if __name__ == "__main__":
    final_image_verification()
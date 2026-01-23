#!/usr/bin/env python3
"""
Script to verify all image paths have been updated to WebP format in the database
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import Session, select

def verify_all_image_updates():
    """Verify all service image paths have been updated to WebP format"""

    print("Verifying all image path updates...")

    with get_session_context() as session:
        # Get all existing services with image paths
        all_services_result = session.exec(select(Service))
        existing_services = all_services_result.all()

        services_with_images = [s for s in existing_services if s.image_path]

        print(f"Found {len(services_with_images)} services with image paths:")

        jpg_count = 0
        webp_count = 0

        for service in services_with_images:
            print(f"  - {service.name} (ID: {service.id}): {service.image_path}")
            if service.image_path.endswith('.jpg'):
                jpg_count += 1
                print(f"    ⚠️  WARNING: Still using JPG extension!")
            elif service.image_path.endswith('.webp'):
                webp_count += 1
                print(f"    ✅ Correctly using WebP extension")
            else:
                print(f"    ℹ️  Using other extension: {os.path.splitext(service.image_path)[1]}")

        print(f"\nSummary:")
        print(f"  JPG extensions: {jpg_count}")
        print(f"  WebP extensions: {webp_count}")
        print(f"  Total services with images: {len(services_with_images)}")

        # Check if the corresponding files exist in the filesystem
        print(f"\nChecking if corresponding files exist in filesystem:")
        missing_files = []
        existing_files = []

        for service in services_with_images:
            # Check if the file exists in the public directory
            file_path = os.path.join('frontend', 'public', service.image_path.lstrip('/'))
            if os.path.exists(file_path):
                print(f"  ✅ {service.image_path} - EXISTS")
                existing_files.append(service.image_path)
            else:
                print(f"  ❌ {service.image_path} - MISSING")
                missing_files.append(service.image_path)

        print(f"\nFiles found: {len(existing_files)}")
        print(f"Missing files: {len(missing_files)}")
        if missing_files:
            print("Missing files:")
            for f in missing_files:
                print(f"  - {f}")

if __name__ == "__main__":
    verify_all_image_updates()
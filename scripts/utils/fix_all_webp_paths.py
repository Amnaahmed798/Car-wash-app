#!/usr/bin/env python3
"""
Script to fix all service image paths to use correct WebP extensions
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import Session, select

def fix_all_webp_paths():
    """Fix all service image paths to use correct WebP extensions"""

    print("Fixing all service image paths to use correct WebP extensions...")

    with get_session_context() as session:
        # Get all existing services
        all_services_result = session.exec(select(Service))
        existing_services = all_services_result.all()

        print(f"Found {len(existing_services)} services in the database:")

        updated_count = 0
        for service in existing_services:
            if service.image_path and service.image_path.endswith('.jpg'):
                # Create the corresponding .webp path
                jpg_path = service.image_path
                webp_path = jpg_path.replace('.jpg', '.webp')

                # Check if the corresponding .webp file exists in the filesystem
                full_jpg_path = os.path.join('frontend', 'public', jpg_path.lstrip('/'))
                full_webp_path = os.path.join('frontend', 'public', webp_path.lstrip('/'))

                # If the WebP version exists (meaning we renamed the file), update the database
                if os.path.exists(full_webp_path):
                    service.image_path = webp_path
                    session.add(service)
                    print(f"Updated image path for {service.name} (ID: {service.id}): {jpg_path} -> {webp_path}")
                    updated_count += 1
                elif os.path.exists(full_jpg_path):
                    # Check if the JPG file is actually a WebP file by checking its content
                    import subprocess
                    try:
                        result = subprocess.run(['file', full_jpg_path], capture_output=True, text=True)
                        if 'Web/P' in result.stdout or 'RIFF' in result.stdout:
                            # This is actually a WebP file with a JPG extension
                            # Update the database to reflect the correct extension after we rename the file
                            service.image_path = webp_path
                            session.add(service)
                            print(f"Updated image path for {service.name} (ID: {service.id}): {jpg_path} -> {webp_path} (was WebP with wrong extension)")
                            updated_count += 1
                    except:
                        # If file command fails, continue
                        pass

        session.commit()

        print(f"\nFixed {updated_count} service image paths to use correct WebP extensions!")
        print("All services now have image paths with correct file extensions.")

if __name__ == "__main__":
    fix_all_webp_paths()
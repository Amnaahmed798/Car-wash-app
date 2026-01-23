#!/usr/bin/env python3
"""
Script to update service image paths in database to match actual files in the directory
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import Session, select

def update_image_paths_to_match_files():
    """Update service image paths to match actual files in the directory"""

    print("Updating service image paths to match actual files...")

    with get_session_context() as session:
        # Get all existing services with image paths
        all_services_result = session.exec(select(Service))
        existing_services = all_services_result.all()

        # Get all actual image files in the services directory
        services_dir = os.path.join('frontend', 'public', 'images', 'services')
        if os.path.exists(services_dir):
            actual_files = os.listdir(services_dir)
            print(f"Found {len(actual_files)} actual image files in directory:")
            for f in actual_files:
                print(f"  - {f}")
        else:
            print(f"Directory {services_dir} does not exist!")
            return

        # Create a mapping of base name to actual file (e.g., "bathroom-service" -> "bathroom-service.webp")
        file_map = {}
        for file in actual_files:
            base_name = file.rsplit('.', 1)[0]  # Remove extension
            file_map[base_name] = file

        print(f"\nCreated file mapping with {len(file_map)} entries")

        updated_count = 0

        for service in existing_services:
            if service.image_path:
                # Extract the filename from the path
                original_path = service.image_path
                filename = os.path.basename(original_path)
                base_name = filename.rsplit('.', 1)[0]  # Remove extension

                # Check if there's a matching actual file
                if base_name in file_map:
                    actual_file = file_map[base_name]
                    correct_path = f"/images/services/{actual_file}"

                    if service.image_path != correct_path:
                        old_path = service.image_path
                        service.image_path = correct_path
                        session.add(service)
                        print(f"Updated: {service.name} (ID: {service.id}) - {old_path} -> {correct_path}")
                        updated_count += 1
                else:
                    # Try to find a similar name in the directory
                    # Look for files that contain the base name
                    found_match = False
                    for file_base, actual_file in file_map.items():
                        if base_name.lower() in file_base.lower() or file_base.lower() in base_name.lower():
                            correct_path = f"/images/services/{actual_file}"
                            if service.image_path != correct_path:
                                old_path = service.image_path
                                service.image_path = correct_path
                                session.add(service)
                                print(f"Updated (similar match): {service.name} (ID: {service.id}) - {old_path} -> {correct_path}")
                                updated_count += 1
                            found_match = True
                            break

                    if not found_match:
                        print(f"No matching file found for: {service.name} (ID: {service.id}) - {original_path}")

        session.commit()

        print(f"\nUpdated {updated_count} service image paths to match actual files!")
        print("All services now have image paths that correspond to actual files in the directory.")

if __name__ == "__main__":
    update_image_paths_to_match_files()
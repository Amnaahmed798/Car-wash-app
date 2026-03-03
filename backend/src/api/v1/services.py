from fastapi import APIRouter, HTTPException, Depends
from typing import List
from sqlmodel import Session
from ...database import get_session
from ...services.service_catalog_service import ServiceCatalogService
from ...models.database_models import Service

router = APIRouter()
service_catalog_service = ServiceCatalogService()

@router.get("/services/public")
async def get_public_services(session: Session = Depends(get_session)):
    """
    Get all active services (public endpoint, no authentication required)
    Returns only active main services and sub-services for public viewing
    """
    try:
        # Get all active services
        services = await service_catalog_service.get_all_services(session, include_inactive=False)

        # Convert services to the expected format
        services_data = []
        for service in services:
            service_data = {
                "id": str(service.id),
                "name": service.name,
                "slug": service.slug,
                "description": service.description,
                "category": service.category,
                "icon": service.icon,
                "is_active": service.is_active,
                "parent_service_id": service.parent_service_id,
                "service_type": service.service_type,
                "created_at": service.created_at.isoformat() if service.created_at else None,
                "updated_at": service.updated_at.isoformat() if service.updated_at else None,
            }
            services_data.append(service_data)

        return services_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve services: {str(e)}")


@router.get("/services")
async def get_services(session: Session = Depends(get_session)):
    """
    Get all available services
    """
    try:
        services = await service_catalog_service.get_all_services(session)

        # Convert services to the expected format
        services_data = []
        for service in services:
            service_data = {
                "id": str(service.id),
                "name": service.name,
                "slug": service.slug,
                "description": service.description,
                "category": service.category,
                "icon": service.icon,
                "is_active": service.is_active,
                "parent_service_id": service.parent_service_id,
                "service_type": service.service_type,
                "created_at": service.created_at.isoformat() if service.created_at else None,
                "updated_at": service.updated_at.isoformat() if service.updated_at else None,
                # Note: The original format had a "price" field which doesn't exist in Service model
                # This would need to be handled differently in a real implementation
            }
            services_data.append(service_data)

        return {
            "status": "success",
            "data": services_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve services: {str(e)}")


@router.get("/admin/services/hierarchy")
async def get_service_hierarchy(session: Session = Depends(get_session)):
    """
    Get services in hierarchical format (main services with their sub-services)
    """
    try:
        all_services = await service_catalog_service.get_all_services(session)

        # Convert services to dictionary for easy lookup
        services_dict = {}
        for service in all_services:
            service_data = {
                "id": str(service.id),
                "name": service.name,
                "slug": service.slug,
                "description": service.description,
                "detailed_description": service.detailed_description,
                "category": service.category,
                "icon": service.icon,
                "image_path": service.image_path,
                "is_active": service.is_active,
                "parent_service_id": service.parent_service_id,
                "service_type": service.service_type,
                "created_at": service.created_at.isoformat() if service.created_at else None,
                "updated_at": service.updated_at.isoformat() if service.updated_at else None,
            }
            services_dict[str(service.id)] = service_data  # Use string ID as key

        # Build the hierarchy - main services with their head categories and sub-categories
        main_services = []
        head_categories_by_main = {}
        sub_categories_by_head = {}

        # Group services by their parent and type
        for service_data in services_dict.values():
            parent_id = service_data["parent_service_id"]
            service_type = service_data["service_type"]

            if parent_id is not None:
                parent_id_str = str(parent_id)  # Ensure parent_id is string

                if service_type == 'head_category':
                    # Head categories belong to main services
                    if parent_id_str not in head_categories_by_main:
                        head_categories_by_main[parent_id_str] = []
                    head_categories_by_main[parent_id_str].append(service_data)
                elif service_type == 'sub_category':
                    # Sub categories belong to head categories
                    if parent_id_str not in sub_categories_by_head:
                        sub_categories_by_head[parent_id_str] = []
                    sub_categories_by_head[parent_id_str].append(service_data)
                else:
                    # Regular sub-services (including 'sub_service' type) belong to main services
                    if parent_id_str not in sub_categories_by_head:
                        sub_categories_by_head[parent_id_str] = []
                    sub_categories_by_head[parent_id_str].append(service_data)
            else:
                # This is a main service (has no parent)
                main_services.append(service_data)

        # Attach head categories to their main services, and sub categories to their head categories
        for main_service in main_services:
            main_service_id = main_service["id"]

            # Get head categories for this main service
            head_categories = head_categories_by_main.get(main_service_id, [])

            # For each head category, attach its sub-categories
            for head_cat in head_categories:
                head_cat_id = head_cat["id"]
                sub_categories = sub_categories_by_head.get(head_cat_id, [])
                head_cat["sub_categories"] = sub_categories

            # Attach head categories (with their sub-categories) to the main service
            main_service["head_categories"] = head_categories

            # Also attach direct sub-services (services that have this main service as parent but are not head categories)
            # These are services with parent_service_id pointing to this main service but not of type 'head_category'
            direct_sub_services = []
            for service_data in services_dict.values():
                if (service_data["parent_service_id"] is not None and
                    str(service_data["parent_service_id"]) == main_service_id and
                    service_data["service_type"] != 'head_category'):
                    # This is a direct sub-service of this main service
                    direct_sub_services.append(service_data)

            # Combine head categories and direct sub-services
            all_sub_services = head_categories + direct_sub_services
            main_service["sub_services"] = all_sub_services

        return {
            "status": "success",
            "data": main_services
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve service hierarchy: {str(e)}")


@router.get("/services/hierarchy")
async def get_public_service_hierarchy(session: Session = Depends(get_session)):
    """
    Get services in hierarchical format (main services with their sub-services) - public endpoint
    """
    try:
        all_services = await service_catalog_service.get_all_services(session, include_inactive=False)

        # Convert services to dictionary for easy lookup
        services_dict = {}
        for service in all_services:
            service_data = {
                "id": str(service.id),
                "name": service.name,
                "slug": service.slug,
                "description": service.description,
                "detailed_description": service.detailed_description,
                "category": service.category,
                "icon": service.icon,
                "image_path": service.image_path,
                "is_active": service.is_active,
                "parent_service_id": service.parent_service_id,
                "service_type": service.service_type,
                "created_at": service.created_at.isoformat() if service.created_at else None,
                "updated_at": service.updated_at.isoformat() if service.updated_at else None,
            }
            services_dict[str(service.id)] = service_data  # Use string ID as key

        # Build the hierarchy - main services with their head categories and sub-categories
        main_services = []
        head_categories_by_main = {}
        sub_categories_by_head = {}

        # Group services by their parent and type
        for service_data in services_dict.values():
            parent_id = service_data["parent_service_id"]
            service_type = service_data["service_type"]

            if parent_id is not None:
                parent_id_str = str(parent_id)  # Ensure parent_id is string

                if service_type == 'head_category':
                    # Head categories belong to main services
                    if parent_id_str not in head_categories_by_main:
                        head_categories_by_main[parent_id_str] = []
                    head_categories_by_main[parent_id_str].append(service_data)
                elif service_type == 'sub_category':
                    # Sub categories belong to head categories
                    if parent_id_str not in sub_categories_by_head:
                        sub_categories_by_head[parent_id_str] = []
                    sub_categories_by_head[parent_id_str].append(service_data)
                else:
                    # Regular sub-services (including 'sub_service' type) belong to main services
                    if parent_id_str not in sub_categories_by_head:
                        sub_categories_by_head[parent_id_str] = []
                    sub_categories_by_head[parent_id_str].append(service_data)
            else:
                # This is a main service (has no parent)
                main_services.append(service_data)

        # Attach head categories to their main services, and sub categories to their head categories
        for main_service in main_services:
            main_service_id = main_service["id"]

            # Get head categories for this main service
            head_categories = head_categories_by_main.get(main_service_id, [])

            # For each head category, attach its sub-categories
            for head_cat in head_categories:
                head_cat_id = head_cat["id"]
                sub_categories = sub_categories_by_head.get(head_cat_id, [])
                head_cat["sub_categories"] = sub_categories

            # Attach head categories (with their sub-categories) to the main service
            main_service["head_categories"] = head_categories

            # Also attach direct sub-services (services that have this main service as parent but are not head categories)
            # These are services with parent_service_id pointing to this main service but not of type 'head_category'
            direct_sub_services = []
            for service_data in services_dict.values():
                if (service_data["parent_service_id"] is not None and
                    str(service_data["parent_service_id"]) == main_service_id and
                    service_data["service_type"] != 'head_category'):
                    # This is a direct sub-service of this main service
                    direct_sub_services.append(service_data)

            # Combine head categories and direct sub-services
            all_sub_services = head_categories + direct_sub_services
            main_service["sub_services"] = all_sub_services

        return {
            "status": "success",
            "data": main_services
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve service hierarchy: {str(e)}")


@router.get("/services/{service_id}")
async def get_service_by_id(service_id: int, session: Session = Depends(get_session)):
    """
    Get a specific service by ID
    """
    try:
        service = await service_catalog_service.get_service_by_id(session, service_id)
        if not service:
            raise HTTPException(status_code=404, detail=f"Service with ID {service_id} not found")

        service_data = {
            "id": str(service.id),
            "name": service.name,
            "slug": service.slug,
            "description": service.description,
            "detailed_description": service.detailed_description,
            "category": service.category,
            "icon": service.icon,
            "image_path": service.image_path,
            "is_active": service.is_active,
            "parent_service_id": service.parent_service_id,
            "service_type": service.service_type,
            "created_at": service.created_at.isoformat() if service.created_at else None,
            "updated_at": service.updated_at.isoformat() if service.updated_at else None,
            # Note: The original format had a "price" field which doesn't exist in Service model
            # This would need to be handled differently in a real implementation
        }

        return {
            "status": "success",
            "data": service_data
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve service: {str(e)}")
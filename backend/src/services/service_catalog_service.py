from typing import List, Optional
from sqlmodel import Session
from ..repositories.service_repository import ServiceRepository
from ..models.database_models import Service, ServiceCreate, ServiceUpdate, ServiceRead


class ServiceCatalogService:
    """
    Service Catalog Service
    Handles service catalog-related business logic using SQLModel
    """

    def __init__(self):
        # This service will use the repository pattern
        pass

    async def get_all_services(self, session: Session, include_inactive: bool = False) -> List[Service]:
        """
        Get all services in the catalog
        :param session: Database session
        :param include_inactive: Whether to include inactive services
        :return: List of services
        """
        return ServiceRepository.get_all_services(session, include_inactive)

    async def get_services_by_category(self, session: Session, category: str, include_inactive: bool = False) -> List[Service]:
        """
        Get services by category
        :param session: Database session
        :param category: The category to filter by (exterior, interior)
        :param include_inactive: Whether to include inactive services
        :return: List of services in the specified category
        """
        all_services = await self.get_all_services(session, include_inactive)
        return [service for service in all_services if service.category == category]

    async def get_service_by_id(self, session: Session, service_id: int) -> Optional[Service]:
        """
        Get a service by its ID
        :param session: Database session
        :param service_id: The ID of the service to retrieve
        :return: The service if found, None otherwise
        """
        return ServiceRepository.get_service_by_id(session, service_id)

    async def get_service_by_slug(self, session: Session, slug: str) -> Optional[Service]:
        """
        Get a service by its slug
        :param session: Database session
        :param slug: The slug of the service to retrieve
        :return: The service if found, None otherwise
        """
        return ServiceRepository.get_service_by_slug(session, slug)

    async def create_service(self, session: Session, service_data: ServiceCreate) -> Service:
        """
        Create a new service in the catalog
        :param session: Database session
        :param service_data: The service data to create
        :return: The created service object
        """
        # Check if service with this slug already exists
        existing_service = await self.get_service_by_slug(session, service_data.slug)
        if existing_service:
            raise ValueError(f"Service with slug '{service_data.slug}' already exists")

        return ServiceRepository.create_service(session, service_data)

    async def update_service(self, session: Session, service_id: int, service_data: ServiceUpdate) -> Service:
        """
        Update an existing service in the catalog
        :param session: Database session
        :param service_id: The ID of the service to update
        :param service_data: The updated service data
        :return: The updated service object
        """
        updated_service = ServiceRepository.update_service(session, service_id, service_data)
        if not updated_service:
            raise ValueError(f"Service with ID {service_id} not found")

        return updated_service

    async def delete_service(self, session: Session, service_id: int) -> bool:
        """
        Delete a service from the catalog
        :param session: Database session
        :param service_id: The ID of the service to delete
        :return: True if deleted, False if not found
        """
        return ServiceRepository.delete_service(session, service_id)

    async def activate_service(self, session: Session, service_id: int) -> Service:
        """
        Activate a service (set is_active to True)
        :param session: Database session
        :param service_id: The ID of the service to activate
        :return: The updated service object
        """
        service = await self.get_service_by_id(session, service_id)
        if not service:
            raise ValueError(f"Service with ID {service_id} not found")

        update_data = ServiceUpdate(is_active=True)
        return await self.update_service(session, service_id, update_data)

    async def deactivate_service(self, session: Session, service_id: int) -> Service:
        """
        Deactivate a service (set is_active to False)
        :param session: Database session
        :param service_id: The ID of the service to deactivate
        :return: The updated service object
        """
        service = await self.get_service_by_id(session, service_id)
        if not service:
            raise ValueError(f"Service with ID {service_id} not found")

        update_data = ServiceUpdate(is_active=False)
        return await self.update_service(session, service_id, update_data)
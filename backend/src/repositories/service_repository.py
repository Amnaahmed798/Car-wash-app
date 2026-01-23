from typing import List, Optional
from sqlmodel import Session, select
from ..models.database_models import Service, ServiceCreate, ServiceUpdate


class ServiceRepository:
    """Repository for service database operations"""

    @staticmethod
    def create_service(session: Session, service_data: ServiceCreate) -> Service:
        """Create a new service in the database"""
        service = Service(
            slug=service_data.slug,
            name=service_data.name,
            description=service_data.description,
            category=service_data.category,  # Use category instead of category_id
            icon=service_data.icon,
            is_active=service_data.is_active,
            parent_service_id=service_data.parent_service_id,
            service_type=service_data.service_type,
            detailed_description=service_data.detailed_description,
            image_path=service_data.image_path,
            sort_order=service_data.sort_order
        )
        session.add(service)
        session.commit()
        session.refresh(service)
        return service

    @staticmethod
    def get_service_by_id(session: Session, service_id: int) -> Optional[Service]:
        """Get a service by its ID"""
        return session.get(Service, service_id)

    @staticmethod
    def get_service_by_slug(session: Session, slug: str) -> Optional[Service]:
        """Get a service by its slug"""
        statement = select(Service).where(Service.slug == slug)
        return session.exec(statement).first()

    @staticmethod
    def get_all_services(session: Session, include_inactive: bool = False) -> List[Service]:
        """Get all services from the database"""
        if include_inactive:
            statement = select(Service)
        else:
            statement = select(Service).where(Service.is_active == True)
        return session.exec(statement).all()

    @staticmethod
    def update_service(session: Session, service_id: int, update_data: ServiceUpdate) -> Optional[Service]:
        """Update a service in the database"""
        service = session.get(Service, service_id)
        if not service:
            return None

        # Update fields if they are provided in the request
        if update_data.name is not None:
            service.name = update_data.name
        if update_data.description is not None:
            service.description = update_data.description
        if update_data.category is not None:
            service.category = update_data.category  # Use category instead of category_id
        if update_data.icon is not None:
            service.icon = update_data.icon
        if update_data.is_active is not None:
            service.is_active = update_data.is_active
        if update_data.parent_service_id is not None:
            service.parent_service_id = update_data.parent_service_id
        if update_data.service_type is not None:
            service.service_type = update_data.service_type
        if update_data.detailed_description is not None:
            service.detailed_description = update_data.detailed_description
        if update_data.image_path is not None:
            service.image_path = update_data.image_path
        if update_data.sort_order is not None:
            service.sort_order = update_data.sort_order

        session.add(service)
        session.commit()
        session.refresh(service)
        return service

    @staticmethod
    def delete_service(session: Session, service_id: int) -> bool:
        """Soft delete a service by setting is_active to False"""
        service = session.get(Service, service_id)
        if not service:
            return False

        service.is_active = False
        session.add(service)
        session.commit()
        return True
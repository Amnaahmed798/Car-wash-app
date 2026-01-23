from typing import List, Optional
from .database import db
from .models.service import Service, ServiceCreateRequest, ServiceUpdateRequest

class ServiceDB:
    """Database operations for services"""

    @staticmethod
    async def create_table():
        """Create the services table if it doesn't exist"""
        async with db.get_connection() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS services (
                    id SERIAL PRIMARY KEY,
                    slug VARCHAR(100) UNIQUE NOT NULL,
                    name VARCHAR(100) NOT NULL,
                    description TEXT,
                    category VARCHAR(50) NOT NULL,
                    icon VARCHAR(50),
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                -- Create indexes
                CREATE INDEX IF NOT EXISTS idx_services_slug ON services(slug);
                CREATE INDEX IF NOT EXISTS idx_services_category ON services(category);
                CREATE INDEX IF NOT EXISTS idx_services_active ON services(is_active);
            """)
            print("Services table created successfully")

    @staticmethod
    async def create_service(service_data: ServiceCreateRequest) -> Service:
        """Create a new service in the database"""
        async with db.get_connection() as conn:
            # For mock implementation, we'll use in-memory storage
            service_id = str(conn.service_id_counter)
            conn.service_id_counter += 1

            service = Service(
                id=service_id,
                slug=service_data.slug,
                name=service_data.name,
                description=service_data.description,
                category=service_data.category,
                icon=service_data.icon,
                isActive=service_data.isActive,
                createdAt=datetime.utcnow(),
                updatedAt=datetime.utcnow()
            )

            conn.services_data[service_id] = service
            return service

    @staticmethod
    async def get_all_services(include_inactive: bool = False) -> List[Service]:
        """Get all services from the database"""
        async with db.get_connection() as conn:
            services = []
            for service in conn.services_data.values():
                if include_inactive or service.isActive:
                    services.append(service)
            return services

    @staticmethod
    async def get_service_by_id(service_id: str) -> Optional[Service]:
        """Get a service by its ID"""
        async with db.get_connection() as conn:
            service = conn.services_data.get(service_id)
            if service and (service.isActive or True):  # For now, return all
                return service
            return None

    @staticmethod
    async def get_service_by_slug(slug: str) -> Optional[Service]:
        """Get a service by its slug"""
        async with db.get_connection() as conn:
            for service in conn.services_data.values():
                if service.slug == slug and (service.isActive or True):  # For now, return all
                    return service
            return None

    @staticmethod
    async def update_service(service_id: str, update_data: ServiceUpdateRequest) -> Optional[Service]:
        """Update a service in the database"""
        async with db.get_connection() as conn:
            service = conn.services_data.get(service_id)
            if not service:
                return None

            # Update fields if they are provided in the request
            if update_data.name is not None:
                service.name = update_data.name
            if update_data.description is not None:
                service.description = update_data.description
            if update_data.category is not None:
                service.category = update_data.category
            if update_data.icon is not None:
                service.icon = update_data.icon
            if update_data.isActive is not None:
                service.isActive = update_data.isActive

            # Update timestamps (in a real implementation)
            service.updatedAt = datetime.utcnow()

            conn.services_data[service_id] = service
            return service

    @staticmethod
    async def delete_service(service_id: str) -> bool:
        """Soft delete a service by setting is_active to False"""
        async with db.get_connection() as conn:
            service = conn.services_data.get(service_id)
            if service:
                service.isActive = False
                conn.services_data[service_id] = service
                return True
            return False
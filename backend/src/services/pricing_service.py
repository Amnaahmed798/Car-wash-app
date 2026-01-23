from typing import List, Dict, Any, Optional
from sqlmodel import Session
from ..repositories.pricing_repository import PricingRepository
from ..repositories.service_repository import ServiceRepository
from ..models.database_models import Pricing, PricingCreate, PricingUpdate


class PricingService:
    """
    Pricing Service
    Handles pricing-related business logic using SQLModel
    """

    def __init__(self):
        # Using repository pattern for database operations
        pass

    async def get_pricing_by_vehicle_type(self, session: Session, vehicle_type: str) -> List[Dict[str, Any]]:
        """
        Get pricing data for all services based on vehicle type
        :param session: Database session
        :param vehicle_type: The vehicle type to get pricing for (sedan, suv, hatchback, bike)
        :return: List of pricing data for all services
        """
        if vehicle_type not in ['sedan', 'suv', 'hatchback', 'bike']:
            raise ValueError(f"Invalid vehicle type: {vehicle_type}")

        # Get pricing records for the specified vehicle type
        return PricingRepository.get_pricing_by_vehicle_type(session, vehicle_type)

    async def get_pricing_by_service_and_vehicle(self, session: Session, service_id: int, vehicle_type: str) -> float:
        """
        Get pricing for a specific service and vehicle type
        :param session: Database session
        :param service_id: The ID of the service
        :param vehicle_type: The vehicle type
        :return: The price for the service and vehicle type
        """
        if vehicle_type not in ['sedan', 'suv', 'hatchback', 'bike']:
            raise ValueError(f"Invalid vehicle type: {vehicle_type}")

        pricing = PricingRepository.get_pricing_by_service_id(session, service_id)
        if not pricing:
            return 0.0

        return pricing.prices.get(vehicle_type, 0.0)

    async def create_pricing(self, session: Session, pricing_data: PricingCreate) -> Pricing:
        """
        Create new pricing information
        :param session: Database session
        :param pricing_data: The pricing data to create
        :return: The created pricing object
        """
        # Verify the service exists
        service = ServiceRepository.get_service_by_id(session, pricing_data.service_id)
        if not service:
            raise ValueError(f"Service with ID {pricing_data.service_id} not found")

        return PricingRepository.create_pricing(session, pricing_data)

    async def update_pricing(self, session: Session, service_id: int, pricing_data: PricingUpdate) -> Pricing:
        """
        Update existing pricing information
        :param session: Database session
        :param service_id: The ID of the service to update pricing for
        :param pricing_data: The updated pricing data
        :return: The updated pricing object
        """
        updated_pricing = PricingRepository.update_pricing(session, service_id, pricing_data)
        if not updated_pricing:
            raise ValueError(f"Pricing for service ID {service_id} not found")

        return updated_pricing

    async def validate_vehicle_type(self, vehicle_type: str) -> bool:
        """
        Validate if the vehicle type is supported
        :param vehicle_type: The vehicle type to validate
        :return: True if valid, False otherwise
        """
        return vehicle_type in ['sedan', 'suv', 'hatchback', 'bike']

    async def calculate_subtotal(self, session: Session, service_ids: List[int], vehicle_type: str) -> float:
        """
        Calculate the subtotal for selected services
        :param session: Database session
        :param service_ids: List of selected service IDs
        :param vehicle_type: The vehicle type
        :return: The calculated subtotal
        """
        if not await self.validate_vehicle_type(vehicle_type):
            raise ValueError(f"Invalid vehicle type: {vehicle_type}")

        subtotal = 0.0
        for service_id in service_ids:
            price = await self.get_pricing_by_service_and_vehicle(session, service_id, vehicle_type)
            subtotal += price

        return subtotal
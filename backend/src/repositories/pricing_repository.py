from typing import List, Optional, Dict, Any
from sqlmodel import Session, select
from ..models.database_models import Pricing, PricingCreate, PricingUpdate, Service
import json


class PricingRepository:
    """Repository for pricing database operations"""

    @staticmethod
    def create_pricing(session: Session, pricing_data: PricingCreate) -> Pricing:
        """Create a new pricing record in the database"""
        pricing = Pricing(
            service_id=pricing_data.service_id,
            prices=json.dumps(pricing_data.prices)
        )
        session.add(pricing)
        session.commit()
        session.refresh(pricing)
        return pricing

    @staticmethod
    def get_pricing_by_service_id(session: Session, service_id: int) -> Optional[Pricing]:
        """Get pricing for a specific service"""
        statement = select(Pricing).where(Pricing.service_id == service_id)
        pricing = session.exec(statement).first()
        if pricing and isinstance(pricing.prices, str):
            # Convert JSON string back to dict for the object
            try:
                pricing.prices = json.loads(pricing.prices)
            except (json.JSONDecodeError, TypeError):
                pricing.prices = {}
        return pricing

    @staticmethod
    def get_pricing_by_vehicle_type(session: Session, vehicle_type: str) -> List[Dict[str, Any]]:
        """Get all pricing records with service details for a specific vehicle type"""
        statement = select(Pricing, Service).join(Service).where(
            Service.is_active == True
        )
        results = session.exec(statement).all()

        pricing_data = []
        for pricing, service in results:
            # Convert JSON string back to dict
            prices_dict = json.loads(pricing.prices) if isinstance(pricing.prices, str) else pricing.prices
            if vehicle_type in prices_dict:
                pricing_data.append({
                    "serviceId": str(service.id),
                    "serviceName": service.name,
                    "serviceSlug": service.slug,
                    "category": service.category,
                    "price": prices_dict[vehicle_type],
                    "description": service.description,
                    "icon": service.icon,
                    "isSelected": False  # Default to not selected
                })

        return pricing_data

    @staticmethod
    def update_pricing(session: Session, service_id: int, update_data: PricingUpdate) -> Optional[Pricing]:
        """Update pricing for a service"""
        statement = select(Pricing).where(Pricing.service_id == service_id)
        pricing = session.exec(statement).first()
        if not pricing:
            return None

        # Update the prices if provided
        if update_data.prices is not None:
            pricing.prices = json.dumps(update_data.prices)

        session.add(pricing)
        session.commit()
        session.refresh(pricing)
        return pricing

    @staticmethod
    def delete_pricing(session: Session, service_id: int) -> bool:
        """Delete pricing for a service"""
        statement = select(Pricing).where(Pricing.service_id == service_id)
        pricing = session.exec(statement).first()
        if not pricing:
            return False

        session.delete(pricing)
        session.commit()
        return True
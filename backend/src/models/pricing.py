from datetime import datetime
from typing import Dict
from pydantic import BaseModel, Field


class Pricing(BaseModel):
    """
    Pricing Entity
    Represents pricing information for a service based on vehicle type
    """
    id: str  # ObjectId string representation - Unique identifier
    serviceId: str = Field(..., description="Reference to service")
    prices: Dict[str, float] = Field(
        ...,
        description="Vehicle type pricing map",
        example={"sedan": 899.00, "suv": 1099.00, "hatchback": 799.00, "bike": 499.00}
    )
    createdAt: datetime = Field(default_factory=datetime.utcnow, description="Record creation timestamp")
    updatedAt: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")

    class Config:
        # Enable alias generation for MongoDB compatibility
        populate_by_name = True
        # Use 'id' for '_id' in MongoDB
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

    def update_timestamp(self):
        """Update the updatedAt field to current time"""
        self.updatedAt = datetime.utcnow()

    def get_price_for_vehicle(self, vehicle_type: str) -> float:
        """
        Get the price for a specific vehicle type
        :param vehicle_type: The vehicle type (sedan, suv, hatchback, bike)
        :return: The price for the vehicle type, or 0.0 if not found
        """
        return self.prices.get(vehicle_type, 0.0)


class PricingCreateRequest(BaseModel):
    """
    Request model for creating pricing information
    """
    serviceId: str = Field(..., description="Reference to service")
    prices: Dict[str, float] = Field(
        ...,
        description="Vehicle type pricing map",
        example={"sedan": 899.00, "suv": 1099.00, "hatchback": 799.00, "bike": 499.00}
    )


class PricingUpdateRequest(BaseModel):
    """
    Request model for updating pricing information
    """
    prices: Dict[str, float] = Field(
        ...,
        description="Vehicle type pricing map",
        example={"sedan": 899.00, "suv": 1099.00, "hatchback": 799.00, "bike": 499.00}
    )


class PricingByVehicleTypeRequest(BaseModel):
    """
    Request model for getting pricing by vehicle type
    """
    vehicle_type: str = Field(..., description="The vehicle type to get pricing for", pattern=r'^(sedan|suv|hatchback|bike)$')
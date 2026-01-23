from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class Vehicle(BaseModel):
    """
    Vehicle Entity
    Represents a vehicle with type, number, and model information
    """
    id: str  # ObjectId string representation - Unique identifier
    type: str = Field(..., description="Vehicle type", pattern=r'^(sedan|suv|hatchback|bike)$')
    number: str = Field(
        ...,
        description="Vehicle registration number (alphanumeric, max 10 chars)",
        min_length=1,
        max_length=10,
        pattern=r'^[A-Za-z0-9]+$'  # Alphanumeric only
    )
    model: str = Field(..., description="Vehicle model (max 30 chars)", max_length=30)
    userId: Optional[str] = Field(None, description="Reference to user (future)")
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


class VehicleCreateRequest(BaseModel):
    """
    Request model for creating a new vehicle
    """
    type: str = Field(..., description="Vehicle type", pattern=r'^(sedan|suv|hatchback|bike)$')
    number: str = Field(
        ...,
        description="Vehicle registration number (alphanumeric, max 10 chars)",
        min_length=1,
        max_length=10,
        pattern=r'^[A-Za-z0-9]+$'  # Alphanumeric only
    )
    model: str = Field(..., description="Vehicle model (max 30 chars)", max_length=30)
    userId: Optional[str] = Field(None, description="Reference to user (future)")


class VehicleUpdateRequest(BaseModel):
    """
    Request model for updating an existing vehicle
    """
    type: Optional[str] = Field(None, description="Vehicle type", pattern=r'^(sedan|suv|hatchback|bike)$')
    number: Optional[str] = Field(
        None,
        description="Vehicle registration number (alphanumeric, max 10 chars)",
        min_length=1,
        max_length=10,
        pattern=r'^[A-Za-z0-9]+$'  # Alphanumeric only
    )
    model: Optional[str] = Field(None, description="Vehicle model (max 30 chars)", max_length=30)
    userId: Optional[str] = Field(None, description="Reference to user (future)")
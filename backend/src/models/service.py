from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class Service(BaseModel):
    """
    Service Entity
    Represents a car wash service with name, description, pricing, and selection state
    """
    id: str  # ObjectId string representation - System UUID for internal identification
    slug: str = Field(..., description="Human-readable identifier for domain use", max_length=100, pattern=r'^[a-z0-9-]+$')
    name: str = Field(..., description="Display name of the service", max_length=100)
    description: Optional[str] = Field(None, description="Brief description of the service", max_length=500)
    category: str = Field(..., description="Service classification", pattern=r'^(exterior|interior|automotive|cleaning|outdoor|full|eco-friendly)$')
    icon: Optional[str] = Field(None, description="Icon identifier or path", max_length=50)
    isActive: bool = Field(True, description="Whether service is available")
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


class ServiceCreateRequest(BaseModel):
    """
    Request model for creating a new service
    """
    slug: str = Field(..., description="Human-readable identifier for domain use", max_length=100, pattern=r'^[a-z0-9-]+$')
    name: str = Field(..., description="Display name of the service", max_length=100)
    description: Optional[str] = Field(None, description="Brief description of the service", max_length=500)
    category: str = Field(..., description="Service classification", pattern=r'^(exterior|interior|automotive|cleaning|outdoor|full|eco-friendly)$')
    icon: Optional[str] = Field(None, description="Icon identifier or path", max_length=50)
    isActive: bool = Field(True, description="Whether service is available")


class ServiceUpdateRequest(BaseModel):
    """
    Request model for updating an existing service
    """
    name: Optional[str] = Field(None, description="Display name of the service", max_length=100)
    description: Optional[str] = Field(None, description="Brief description of the service", max_length=500)
    category: Optional[str] = Field(None, description="Service classification", pattern=r'^(exterior|interior)$')
    icon: Optional[str] = Field(None, description="Icon identifier or path", max_length=50)
    isActive: Optional[bool] = Field(None, description="Whether service is available")
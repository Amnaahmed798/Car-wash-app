from sqlmodel import SQLModel, Field, Relationship
from typing import Optional
import uuid
from datetime import datetime
from enum import Enum

class ExtensionRequestStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"

class ExtensionRequest(SQLModel, table=True):
    __tablename__ = "extension_requests"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    booking_id: uuid.UUID = Field(foreign_key="bookings.id", index=True)
    washer_id: uuid.UUID = Field(foreign_key="users.id", index=True)
    requested_minutes: int = Field(description="Number of minutes requested")
    reason: Optional[str] = Field(default=None, description="Reason for extension request")
    status: ExtensionRequestStatus = Field(default=ExtensionRequestStatus.PENDING)
    admin_id: Optional[uuid.UUID] = Field(default=None, foreign_key="users.id", description="Admin who handled the request")
    admin_notes: Optional[str] = Field(default=None, description="Admin notes for approval/rejection")
    requested_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    booking: "Booking" = Relationship(back_populates="extension_requests")
    washer: "User" = Relationship(sa_relationship_kwargs={"foreign_keys": "[ExtensionRequest.washer_id]"})
    admin: Optional["User"] = Relationship(sa_relationship_kwargs={"foreign_keys": "[ExtensionRequest.admin_id]"})

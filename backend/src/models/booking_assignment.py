from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
import uuid
from datetime import datetime
from enum import Enum

class BookingAssignmentStatus(str, Enum):
    PENDING = "PENDING"
    ASSIGNED = "ASSIGNED"
    CONFIRMED = "CONFIRMED"
    ON_THE_WAY = "ON_THE_WAY"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"

class BookingAssignment(SQLModel, table=True):
    __tablename__ = "booking_assignments"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    booking_id: uuid.UUID = Field(foreign_key="bookings.id", index=True)
    washer_id: uuid.UUID = Field(foreign_key="users.id", index=True)
    status: BookingAssignmentStatus = Field(default=BookingAssignmentStatus.PENDING)  # Washer must accept
    estimated_duration_minutes: Optional[int] = Field(default=None, description="Estimated service duration in minutes provided by admin")
    extended_minutes: Optional[int] = Field(default=None, description="Additional minutes granted via extension")
    deadline_extended: Optional[datetime] = Field(default=None, description="New deadline after extension")
    assigned_at: datetime = Field(default_factory=datetime.utcnow)
    confirmed_at: Optional[datetime] = Field(default=None)
    started_at: Optional[datetime] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    booking: "Booking" = Relationship(back_populates="assignments")
    washer: "User" = Relationship()
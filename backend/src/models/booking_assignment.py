from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
import uuid
from datetime import datetime
from enum import Enum

class BookingAssignmentStatus(str, Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"

class BookingAssignment(SQLModel, table=True):
    __tablename__ = "booking_assignments"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    booking_id: uuid.UUID = Field(foreign_key="bookings.id", index=True)
    washer_id: uuid.UUID = Field(foreign_key="users.id", index=True)
    status: BookingAssignmentStatus = Field(default=BookingAssignmentStatus.CONFIRMED)
    assigned_at: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    booking: "Booking" = Relationship(back_populates="assignments")
    washer: "User" = Relationship()
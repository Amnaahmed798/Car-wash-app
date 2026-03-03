from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import JSONB
from typing import Optional, List
from datetime import datetime
from enum import Enum
import uuid
from pydantic import BaseModel


class UserRole(str, Enum):
    CUSTOMER = "CUSTOMER"
    WASHER = "WASHER"
    ADMIN = "ADMIN"


class UserStatus(str, Enum):
    # Customer statuses
    ACTIVE = "ACTIVE"
    BLOCKED = "BLOCKED"

    # Washer statuses
    PENDING_APPROVAL = "PENDING_APPROVAL"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    SUSPENDED = "SUSPENDED"

    # Admin statuses
    ADMIN_ACTIVE = "ADMIN_ACTIVE"


class UserBase(SQLModel):
    email: str = Field(unique=True, index=True, max_length=255)
    full_name: str = Field(max_length=255)
    role: UserRole = Field(sa_column_kwargs={"default": UserRole.CUSTOMER})
    status: UserStatus = Field(sa_column_kwargs={"default": UserStatus.PENDING_APPROVAL})
    email_verified: bool = Field(default=False)
    phone_number: Optional[str] = Field(default=None, max_length=20)
    cnic_id: Optional[str] = Field(default=None, max_length=50)
    service_area: Optional[str] = Field(default=None, max_length=100)
    vehicle_details: Optional[dict] = Field(default=None, sa_column=Column(JSONB))
    latitude: Optional[float] = Field(default=None)
    longitude: Optional[float] = Field(default=None)
    profile_picture: Optional[str] = Field(default=None, max_length=500)
    is_online: bool = Field(default=False)
    last_seen: Optional[datetime] = Field(default=None)

    @property
    def service_area_display(self) -> str:
        """Return service area as string, empty string if None"""
        return self.service_area if self.service_area else ""


class User(UserBase, table=True):
    __tablename__ = "users"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    password_hash: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = Field(default=None)

    # Relationships
    bookings_as_customer: List["Booking"] = Relationship(
        back_populates="customer",
        sa_relationship_kwargs={"foreign_keys": "Booking.customer_id"}
    )
    bookings_as_washer: List["Booking"] = Relationship(
        back_populates="washer",
        sa_relationship_kwargs={"foreign_keys": "Booking.washer_id"}
    )
    verifications: List["Verification"] = Relationship(back_populates="user")


class UserCreate(UserBase):
    password: str


class UserUpdate(SQLModel):
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    cnic_id: Optional[str] = None
    service_area: Optional[str] = None
    vehicle_details: Optional[dict] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    profile_picture: Optional[str] = None
    is_online: Optional[bool] = None


class UserRead(UserBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    profile_picture: Optional[str] = None
    is_online: bool = False
    last_seen: Optional[datetime] = None


class VerificationType(str, Enum):
    EMAIL = "EMAIL"
    PHONE = "PHONE"


class VerificationBase(SQLModel):
    user_id: uuid.UUID = Field(foreign_key="users.id", index=True)
    verification_type: VerificationType
    verification_code: str = Field(max_length=10, index=True)
    expires_at: datetime = Field(index=True)
    attempts: int = Field(default=0)
    verified_at: Optional[datetime] = Field(default=None)


class Verification(VerificationBase, table=True):
    __tablename__ = "verifications"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship
    user: User = Relationship(back_populates="verifications")


class VerificationCreate(VerificationBase):
    pass


class VerificationRead(VerificationBase):
    id: uuid.UUID
    created_at: datetime


class BookingStatus(str, Enum):
    PENDING = "PENDING"
    TEAM_FORMED = "TEAM_FORMED"
    ON_THE_WAY = "ON_THE_WAY"
    ASSIGNED = "ASSIGNED"
    ACCEPTED = "ACCEPTED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class VehicleType(str, Enum):
    sedan = "sedan"
    suv = "suv"
    hatchback = "hatchback"
    bike = "bike"


class BookingBase(SQLModel):
    customer_id: uuid.UUID = Field(foreign_key="users.id", index=True)
    washer_id: Optional[uuid.UUID] = Field(default=None, foreign_key="users.id", index=True)  # Added washer_id field
    team_size: Optional[int] = Field(default=1, sa_column_kwargs={"default": 1})  # Size of the team requested
    service_type: str = Field(max_length=100)
    vehicle_type: VehicleType
    status: BookingStatus = Field(sa_column_kwargs={"default": BookingStatus.PENDING})
    booking_date: datetime = Field()
    assigned_at: Optional[datetime] = Field(default=None)
    accepted_at: Optional[datetime] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)
    total_amount: float = Field(sa_column_kwargs={"default": 0.0})
    selected_services: Optional[List[dict]] = Field(default=[], sa_column=Column(JSONB))
    location: Optional[str] = Field(default=None, max_length=255)  # Location provided during booking
    latitude: Optional[float] = Field(default=None)
    longitude: Optional[float] = Field(default=None)


class Booking(BookingBase, table=True):
    __tablename__ = "bookings"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    customer: User = Relationship(
        back_populates="bookings_as_customer",
        sa_relationship_kwargs={"foreign_keys": "Booking.customer_id"}
    )
    washer: Optional[User] = Relationship(
        back_populates="bookings_as_washer",
        sa_relationship_kwargs={"foreign_keys": "Booking.washer_id"}
    )
    assignments: List["BookingAssignment"] = Relationship(
        back_populates="booking",
        sa_relationship_kwargs={"lazy": "select"}
    )
    extension_requests: List["ExtensionRequest"] = Relationship(
        back_populates="booking",
        sa_relationship_kwargs={"lazy": "select"}
    )


class BookingCreate(BookingBase):
    pass


class BookingRead(BookingBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    selected_services: Optional[List[dict]] = []
    location: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


# Pydantic models for authentication requests/responses
class LoginRequest(BaseModel):
    email: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserRead


class CustomerRegisterRequest(BaseModel):
    email: str
    full_name: str
    password: str
    phone_number: Optional[str] = None
    accept_terms: bool = True


class WasherRegisterRequest(BaseModel):
    email: str
    full_name: str
    password: str
    phone_number: str  # Required for washers
    cnic_id: str       # Required for washers
    service_area: str  # Required for washers
    vehicle_details: dict  # Required for washers
    accept_terms: bool = True


class RegisterResponse(BaseModel):
    message: str
    user_id: uuid.UUID


class VerifyEmailRequest(BaseModel):
    user_id: uuid.UUID
    verification_code: str


class ForgotPasswordRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    reset_token: str
    new_password: str
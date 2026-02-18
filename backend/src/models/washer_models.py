from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime
from enum import Enum
import uuid
from pydantic import BaseModel


class WasherDashboardResponse(SQLModel):
    """Response model for washer dashboard overview"""
    total_bookings: int
    active_bookings: int
    completed_bookings: int
    lifetime_earnings: float
    pending_bookings_count: int
    pending_earnings_amount: float
    availability_status: str
    bookings: List['BookingRead']
    earnings_summary: 'EarningsSummaryRead'


class BookingRead(SQLModel):
    """Response model for booking data"""
    id: uuid.UUID
    customer_id: uuid.UUID
    customer_name: str
    car_details: str
    service_type: str
    vehicle_type: str
    status: str
    booking_date: datetime
    assigned_at: Optional[datetime] = None
    accepted_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    total_amount: float
    created_at: datetime
    updated_at: datetime


class EarningsSummaryRead(SQLModel):
    """Response model for earnings summary"""
    lifetime_earnings: float
    current_month_earnings: float
    pending_earnings: float
    received_earnings: float
    currency: str = "SAR"


class UpdateBookingStatusRequest(SQLModel):
    """Request model for updating booking status"""
    status: str


class UpdateAvailabilityRequest(SQLModel):
    """Request model for updating availability"""
    is_online: bool
    reason: Optional[str] = None


class UpdateWasherProfileRequest(SQLModel):
    """Request model for updating washer profile"""
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    vehicle_details: Optional[dict] = None
    service_area: Optional[str] = None


class EarningsResponse(SQLModel):
    """Response model for earnings data"""
    summary: EarningsSummaryRead
    breakdown: List['MonthlyEarnings']
    details: List['EarningEntry']


class MonthlyEarnings(SQLModel):
    """Response model for monthly earnings breakdown"""
    month_year: str
    total_earnings: float
    amount_received: float
    amount_pending: float
    payment_status: str


class EarningEntry(SQLModel):
    """Response model for individual earning entry"""
    booking_id: str
    service_name: str
    completion_date: datetime
    amount_earned: float
    payment_status: str
    payment_date: Optional[datetime] = None


class AvailabilityStatus(SQLModel):
    """Response model for availability status"""
    is_online: bool
    last_updated: datetime
    reason: Optional[str] = None
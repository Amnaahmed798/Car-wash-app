from sqlmodel import Session, select
from typing import List, Optional, Dict, Any
from datetime import datetime, date, timedelta
from decimal import Decimal
import uuid
from ..models.auth_models import User, UserRole
from ..models.auth_models import Booking, BookingStatus
from ..models.washer_models import (
    WasherDashboardResponse,
    EarningsSummaryRead,
    MonthlyEarnings,
    EarningEntry
)


class WasherService:
    def __init__(self, session: Session):
        self.session = session

    def get_dashboard_overview(self, washer_id: uuid.UUID) -> Dict[str, Any]:
        """
        Get dashboard overview data for a specific washer
        """
        # Get total bookings
        total_bookings_query = select(Booking).where(Booking.washer_id == washer_id)
        total_bookings_result = self.session.exec(total_bookings_query).all()
        total_bookings = len(total_bookings_result)

        # Get active bookings (PENDING, ACCEPTED, IN_PROGRESS)
        active_statuses = [BookingStatus.PENDING, BookingStatus.ACCEPTED, BookingStatus.IN_PROGRESS]
        active_bookings_query = select(Booking).where(
            (Booking.washer_id == washer_id) &
            (Booking.status.in_(active_statuses))
        )
        active_bookings_result = self.session.exec(active_bookings_query).all()
        active_bookings = len(active_bookings_result)

        # Get completed bookings
        completed_bookings_query = select(Booking).where(
            (Booking.washer_id == washer_id) &
            (Booking.status == BookingStatus.COMPLETED)
        )
        completed_bookings_result = self.session.exec(completed_bookings_query).all()
        completed_bookings = len(completed_bookings_result)

        # Calculate lifetime earnings from completed bookings
        lifetime_earnings = sum(booking.total_amount for booking in completed_bookings_result if booking.total_amount)

        # Get pending bookings count
        pending_bookings_query = select(Booking).where(
            (Booking.washer_id == washer_id) &
            (Booking.status == BookingStatus.PENDING)
        )
        pending_bookings_result = self.session.exec(pending_bookings_query).all()
        pending_bookings_count = len(pending_bookings_result)

        # Calculate pending earnings (completed but not yet paid - simplified as unpaid completed bookings)
        pending_earnings_amount = sum(
            booking.total_amount for booking in completed_bookings_result
            if booking.status == BookingStatus.COMPLETED
        )

        # For availability status, we'll return a default value
        # In a real implementation, this would come from a washer availability table
        availability_status = "online"

        # Prepare response data
        dashboard_data = {
            "total_bookings": total_bookings,
            "active_bookings": active_bookings,
            "completed_bookings": completed_bookings,
            "lifetime_earnings": float(lifetime_earnings),
            "pending_bookings_count": pending_bookings_count,
            "pending_earnings_amount": float(pending_earnings_amount),
            "availability_status": availability_status,
            "bookings": [],
            "earnings_summary": {
                "lifetime_earnings": float(lifetime_earnings),
                "current_month_earnings": self._get_current_month_earnings(washer_id),
                "pending_earnings": float(pending_earnings_amount),
                "received_earnings": float(lifetime_earnings - pending_earnings_amount),
                "currency": "SAR"
            }
        }

        # Add booking details to response
        for booking in total_bookings_result:
            booking_data = {
                "id": booking.id,
                "customer_id": booking.customer_id,
                "customer_name": booking.customer.full_name if booking.customer else "Unknown Customer",
                "car_details": booking.car_details or "",
                "service_type": booking.service_type,
                "vehicle_type": booking.vehicle_type,
                "status": booking.status.value,
                "booking_date": booking.booking_date,
                "assigned_at": booking.assigned_at,
                "accepted_at": booking.accepted_at,
                "completed_at": booking.completed_at,
                "total_amount": booking.total_amount,
                "created_at": booking.created_at,
                "updated_at": booking.updated_at
            }
            dashboard_data["bookings"].append(booking_data)

        return dashboard_data

    def _get_current_month_earnings(self, washer_id: uuid.UUID) -> float:
        """
        Helper method to get current month earnings
        """
        from datetime import datetime

        # Get current month's completed bookings
        today = datetime.utcnow()
        start_of_month = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        completed_this_month = select(Booking).where(
            (Booking.washer_id == washer_id) &
            (Booking.status == BookingStatus.COMPLETED) &
            (Booking.completed_at >= start_of_month)
        )

        bookings = self.session.exec(completed_this_month).all()
        return sum(booking.total_amount for booking in bookings if booking.total_amount)

    def get_earnings(
        self,
        washer_id: uuid.UUID,
        period: str = "monthly",
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """
        Get earnings data for a specific washer
        """
        # Get all completed bookings for the washer
        completed_bookings_query = select(Booking).where(
            (Booking.washer_id == washer_id) &
            (Booking.status == BookingStatus.COMPLETED)
        )

        if start_date:
            completed_bookings_query = completed_bookings_query.where(Booking.completed_at >= start_date)

        if end_date:
            completed_bookings_query = completed_bookings_query.where(Booking.completed_at <= end_date)

        completed_bookings = self.session.exec(completed_bookings_query).all()

        # Calculate summary
        total_earnings = sum(booking.total_amount for booking in completed_bookings if booking.total_amount)

        # Calculate by period
        breakdown = []
        if period == "monthly":
            breakdown = self._calculate_monthly_breakdown(completed_bookings)
        elif period == "weekly":
            breakdown = self._calculate_weekly_breakdown(completed_bookings)
        elif period == "daily":
            breakdown = self._calculate_daily_breakdown(completed_bookings)

        # Create earning entries
        details = []
        for booking in completed_bookings:
            if booking.completed_at:
                entry = {
                    "booking_id": str(booking.id),
                    "service_name": booking.service_type,
                    "completion_date": booking.completed_at,
                    "amount_earned": booking.total_amount,
                    "payment_status": "PAID",  # Simplified - in real app, this would track actual payment status
                    "payment_date": booking.completed_at  # Simplified - assumes payment on completion
                }
                details.append(entry)

        earnings_data = {
            "summary": {
                "lifetime_earnings": float(total_earnings),
                "current_month_earnings": self._get_current_month_earnings(washer_id),
                "pending_earnings": 0.0,  # Simplified - in real app, this would track unpaid amounts
                "received_earnings": float(total_earnings),
                "currency": "SAR"
            },
            "breakdown": breakdown,
            "details": details
        }

        return earnings_data

    def _calculate_monthly_breakdown(self, bookings: List[Booking]) -> List[Dict[str, Any]]:
        """
        Calculate monthly earnings breakdown
        """
        monthly_data = {}

        for booking in bookings:
            if booking.completed_at:
                month_key = booking.completed_at.strftime("%B %Y")  # e.g., "January 2026"

                if month_key not in monthly_data:
                    monthly_data[month_key] = {
                        "total_earnings": 0.0,
                        "amount_received": 0.0,
                        "amount_pending": 0.0,
                        "payment_status": "PAID"  # Simplified
                    }

                monthly_data[month_key]["total_earnings"] += float(booking.total_amount or 0)
                monthly_data[month_key]["amount_received"] += float(booking.total_amount or 0)

        breakdown = []
        for month_year, data in monthly_data.items():
            breakdown.append({
                "month_year": month_year,
                "total_earnings": data["total_earnings"],
                "amount_received": data["amount_received"],
                "amount_pending": data["amount_pending"],
                "payment_status": data["payment_status"]
            })

        # Sort by date (most recent first)
        breakdown.sort(key=lambda x: datetime.strptime(x["month_year"], "%B %Y"), reverse=True)

        return breakdown

    def _calculate_weekly_breakdown(self, bookings: List[Booking]) -> List[Dict[str, Any]]:
        """
        Calculate weekly earnings breakdown
        """
        # Simplified implementation - just group by week number
        weekly_data = {}

        for booking in bookings:
            if booking.completed_at:
                week_key = booking.completed_at.strftime("Week %U of %Y")  # e.g., "Week 05 of 2026"

                if week_key not in weekly_data:
                    weekly_data[week_key] = {
                        "total_earnings": 0.0,
                        "amount_received": 0.0,
                        "amount_pending": 0.0,
                        "payment_status": "PAID"
                    }

                weekly_data[week_key]["total_earnings"] += float(booking.total_amount or 0)
                weekly_data[week_key]["amount_received"] += float(booking.total_amount or 0)

        breakdown = []
        for week, data in weekly_data.items():
            breakdown.append({
                "month_year": week,  # Using month_year field for consistency
                "total_earnings": data["total_earnings"],
                "amount_received": data["amount_received"],
                "amount_pending": data["amount_pending"],
                "payment_status": data["payment_status"]
            })

        return breakdown

    def _calculate_daily_breakdown(self, bookings: List[Booking]) -> List[Dict[str, Any]]:
        """
        Calculate daily earnings breakdown
        """
        daily_data = {}

        for booking in bookings:
            if booking.completed_at:
                day_key = booking.completed_at.strftime("%Y-%m-%d")  # e.g., "2026-01-23"

                if day_key not in daily_data:
                    daily_data[day_key] = {
                        "total_earnings": 0.0,
                        "amount_received": 0.0,
                        "amount_pending": 0.0,
                        "payment_status": "PAID"
                    }

                daily_data[day_key]["total_earnings"] += float(booking.total_amount or 0)
                daily_data[day_key]["amount_received"] += float(booking.total_amount or 0)

        breakdown = []
        for day, data in daily_data.items():
            breakdown.append({
                "month_year": day,  # Using month_year field for consistency
                "total_earnings": data["total_earnings"],
                "amount_received": data["amount_received"],
                "amount_pending": data["amount_pending"],
                "payment_status": data["payment_status"]
            })

        return breakdown
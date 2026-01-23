"""
API v1 package initialization
"""
from .pricing import router as pricing_router
from .services import router as services_router
from .auth import router as auth_router
from .bookings import router as bookings_router
from .admin import router as admin_router
from .categories import router as categories_router
from .stcpay import router as stcpay_router
from .payment_processor import router as payment_router
from .geocoding import router as geocoding_router

__all__ = ["pricing_router", "services_router", "auth_router", "bookings_router", "admin_router", "categories_router", "stcpay_router", "payment_router", "geocoding_router"]
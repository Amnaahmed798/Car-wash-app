import os
import logging
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware import Middleware
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from .api.v1 import pricing_router, services_router, bookings_router, admin_router, stcpay_router, payment_router, geocoding_router
from .api.v1.washer import router as washer_router
from .api.v1.washer_extension import router as washer_extension_router
from .api.v1.auth import router as auth_router, callback_router
from .api.v1.categories import router as categories_router
from .api.v1.admin_washers_tracking import router as tracking_router
from .database import Database

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Request logging middleware
async def log_requests(request, call_next):
    start_time = datetime.utcnow()
    response = await call_next(request)
    process_time = (datetime.utcnow() - start_time).total_seconds()

    logger.info(f"Request: {request.method} {request.url.path} - Status: {response.status_code} - Process Time: {process_time:.4f}s")

    # Add process time to response headers
    response.headers["X-Process-Time"] = str(process_time)

    return response

# Security headers middleware
async def security_headers_middleware(request, call_next):
    response = await call_next(request)
    # Add security headers
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"  # or "SAMEORIGIN" if needed
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

    # Allow CDN resources for Swagger UI documentation
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; img-src 'self' data: https:; font-src 'self' https://cdn.jsdelivr.net; connect-src 'self'; frame-ancestors 'none';"
    return response

# Create FastAPI app instance
app = FastAPI(
    title="Car Wash Service API",
    description="API for car wash service customization and pricing",
    version="1.0.0"
)

# Initialize rate limiter (after app is created)
limiter = Limiter(key_func=get_remote_address)

# Add rate limiting middleware to the app
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Frontend origin
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],  # Specific HTTP methods
    allow_headers=["*"],
    # Expose headers for client-side access
    expose_headers=["Access-Control-Allow-Origin"]
)

# Include API routers
app.include_router(
    auth_router,
    prefix="/api/v1",
    tags=["auth"]
)

app.include_router(
    pricing_router,
    prefix="/api/v1",
    tags=["pricing"]
)

app.include_router(
    services_router,
    prefix="/api/v1",
    tags=["services"]
)


app.include_router(
    categories_router,
    prefix="/api/v1",
    tags=["categories"]
)

app.include_router(
    bookings_router,
    prefix="/api/v1",
    tags=["bookings"]
)

app.include_router(
    admin_router,
    prefix="/api/v1",
    tags=["admin"]
)

app.include_router(
    stcpay_router,
    prefix="/api/v1",
    tags=["stcpay"]
)

app.include_router(
    payment_router,
    prefix="/api/v1",
    tags=["payment"]
)

app.include_router(
    geocoding_router,
    prefix="/api/v1",
    tags=["geocoding"]
)

app.include_router(
    washer_router,
    prefix="/api/v1",
    tags=["washer"]
)

app.include_router(
    washer_extension_router,
    prefix="/api/v1",
    tags=["washer"]
)

app.include_router(
    tracking_router,
    prefix="/api/v1",
    tags=["admin"]
)

# Include callback router separately without the /api/v1 prefix
app.include_router(
    callback_router,
    prefix="",  # No prefix to make it accessible at /api/auth/callback
    tags=["callback"]
)

# Mount static files for uploads directory
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Initialize database instance
database = Database()

# Event handlers for startup and shutdown
@app.on_event("startup")
def startup_event():
    database.connect()
    print("Database connected and tables created")

@app.on_event("shutdown")
def shutdown_event():
    database.disconnect()
    print("Database disconnected")

# Apply request logging middleware
app.middleware("http")(log_requests)

# Apply security headers middleware
app.middleware("http")(security_headers_middleware)

# Root endpoint for health check
@app.get("/")
def read_root():
    return {"message": "Car Wash Service API is running"}

# Health check endpoint
@app.get("/health")
def health_check():
    import time
    from sqlalchemy import text
    start_time = time.time()

    # Check database connectivity
    try:
        from .database import engine
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    response_time = (time.time() - start_time) * 1000  # Convert to milliseconds

    return {
        "status": "healthy" if db_status == "healthy" else "unhealthy",
        "service": "car-wash-api",
        "database": db_status,
        "response_time_ms": round(response_time, 2),
        "timestamp": datetime.utcnow().isoformat()
    }

# Metrics endpoint
@app.get("/metrics")
def metrics():
    import psutil
    import os

    # Get system metrics
    cpu_percent = psutil.cpu_percent(interval=1)
    memory_percent = psutil.virtual_memory().percent
    disk_percent = psutil.disk_usage('/').percent

    return {
        "cpu_percent": cpu_percent,
        "memory_percent": memory_percent,
        "disk_percent": disk_percent,
        "process_count": len(psutil.pids()),
        "timestamp": datetime.utcnow().isoformat()
    }
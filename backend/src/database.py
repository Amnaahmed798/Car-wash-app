import logging
from sqlmodel import create_engine, Session, SQLModel
from sqlalchemy.pool import QueuePool
import os
from dotenv import load_dotenv
from contextlib import contextmanager
from typing import Generator
from fastapi import Depends
from .models.database_models import Service, Pricing
from .models.auth_models import User, Booking
from .models.booking_assignment import BookingAssignment
from .models.extension_request import ExtensionRequest

# Set up logger
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Database connection settings - for Neon PostgreSQL
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://username:password@ep-xxx-neon-project-123456.us-east-1.aws.neon.tech/dbname?sslmode=require")

# Validate that the database URL is properly configured
if "ep-xxx-neon-project" in DATABASE_URL:
    print("WARNING: Using placeholder database URL. Please configure your Neon PostgreSQL connection string.")
    print("Example: postgresql://username:password@ep-xxx-neon-project-123456.us-east-1.aws.neon.tech/dbname?sslmode=require")

# Create engine with connection pooling for Neon PostgreSQL
engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,  # Verify connections before use
    pool_recycle=300,    # Recycle connections after 5 minutes
    echo=False           # Set to True for SQL debugging
)


def create_db_and_tables():
    """Create database tables if they don't exist"""
    try:
        SQLModel.metadata.create_all(engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create database tables: {str(e)}")
        raise


@contextmanager
def get_session_context() -> Generator[Session, None, None]:
    """Get a database session context manager"""
    with Session(engine) as session:
        yield session


def get_session() -> Generator[Session, None, None]:
    """Get a database session for FastAPI dependency injection"""
    with Session(engine) as session:
        yield session


# Global database instance
class Database:
    def __init__(self):
        self.engine = engine

    def connect(self):
        """Initialize the database connection"""
        try:
            create_db_and_tables()
            logger.info("Database connection initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database connection: {str(e)}")
            raise

    def disconnect(self):
        """Close the database connection"""
        # SQLAlchemy engines are typically long-lived and don't need explicit disconnection
        logger.info("Database disconnected")
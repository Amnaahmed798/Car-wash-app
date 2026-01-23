from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, JSON
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum
import uuid
from pydantic import BaseModel


class CategoryBase(SQLModel):
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100, unique=True, regex=r'^[a-z0-9-]+$')
    description: Optional[str] = Field(None, max_length=500)
    is_active: bool = Field(default=True)


class Category(CategoryBase, table=True):
    __tablename__ = "categories"

    id: Optional[int] = Field(default=None, primary_key=True)
    parent_id: Optional[int] = Field(default=None, foreign_key="categories.id")
    sort_order: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    children: List["Category"] = Relationship(
        back_populates="parent",
        sa_relationship_kwargs={"remote_side": "Category.id"}
    )
    parent: Optional["Category"] = Relationship(back_populates="children")


class ServiceBase(SQLModel):
    slug: str = Field(..., max_length=100, unique=True, regex=r'^[a-z0-9-]+$')
    name: str = Field(..., max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    category: str = Field(..., max_length=50)  # Keep original category field for now
    icon: Optional[str] = Field(None, max_length=50)
    is_active: bool = Field(default=True)


class Service(ServiceBase, table=True):
    __tablename__ = "services"

    id: Optional[int] = Field(default=None, primary_key=True)
    parent_service_id: Optional[int] = Field(default=None, foreign_key="services.id")
    service_type: str = Field(default="sub_service", regex=r'^(main_service|head_category|sub_category|sub_service)$')  # main service, head category, or sub category
    detailed_description: Optional[str] = Field(None, max_length=2000)  # Detailed description for detail pages
    image_path: Optional[str] = Field(None, max_length=500)  # Path to service-specific image
    sort_order: int = Field(default=0)  # Order to display services
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    children: List["Service"] = Relationship(
        back_populates="parent",
        sa_relationship_kwargs={"remote_side": "Service.id"}
    )
    parent: Optional["Service"] = Relationship(back_populates="children")
    # Relationship to Category using the existing category field (which likely contains category slug)
    # For now, we'll use a manual join condition or remove this relationship if it's causing issues
    pricing: List["Pricing"] = Relationship(back_populates="service")


class Pricing(SQLModel, table=True):
    __tablename__ = "pricing"

    id: Optional[int] = Field(default=None, primary_key=True)
    service_id: int = Field(foreign_key="services.id")
    prices: str = Field(default='{}', sa_column=JSON)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship with service
    service: Service = Relationship(back_populates="pricing")


class MembershipBase(SQLModel):
    name: str = Field(max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    discount_percentage: float = Field(default=0.0)
    duration_months: int = Field(default=1)


class Membership(MembershipBase, table=True):
    __tablename__ = "memberships"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class MediaBase(SQLModel):
    filename: str = Field(max_length=255)
    original_filename: str = Field(max_length=255)
    file_path: str = Field(max_length=500)
    file_size: int
    content_type: str = Field(max_length=100)
    file_category: str = Field(max_length=50)  # image, document, etc.
    uploaded_by: uuid.UUID = Field(foreign_key="users.id")


class Media(MediaBase, table=True):
    __tablename__ = "media"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)




class ServiceCreate(ServiceBase):
    parent_service_id: Optional[int] = None
    service_type: str = "sub_service"
    detailed_description: Optional[str] = None
    image_path: Optional[str] = None
    sort_order: int = 0


class ServiceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None  # Keep original category field
    icon: Optional[str] = None
    is_active: Optional[bool] = None
    parent_service_id: Optional[int] = None
    service_type: Optional[str] = None
    detailed_description: Optional[str] = None
    image_path: Optional[str] = None
    sort_order: Optional[int] = None




class ServiceCreate(ServiceBase):
    parent_service_id: Optional[int] = None
    service_type: str = "sub_service"
    detailed_description: Optional[str] = None
    image_path: Optional[str] = None
    sort_order: int = 0
    category_id: Optional[int] = None  # Added category_id for service-category relationship


class ServiceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None  # Original category field
    icon: Optional[str] = None
    is_active: Optional[bool] = None
    parent_service_id: Optional[int] = None
    service_type: Optional[str] = None
    detailed_description: Optional[str] = None
    image_path: Optional[str] = None
    sort_order: Optional[int] = None


class CategoryCreate(CategoryBase):
    parent_id: Optional[int] = None
    sort_order: int = 0


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    slug: Optional[str] = None
    description: Optional[str] = None
    parent_id: Optional[int] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None


class CategoryRead(CategoryBase):
    id: int
    parent_id: Optional[int] = None
    sort_order: int
    created_at: datetime
    updated_at: datetime


class CategoryHierarchyRead(CategoryBase):
    id: int
    parent_id: Optional[int] = None
    sort_order: int
    created_at: datetime
    updated_at: datetime
    children: List['CategoryRead'] = []


class ServiceRead(ServiceBase):
    id: int
    parent_service_id: Optional[int] = None
    service_type: str
    detailed_description: Optional[str] = None
    image_path: Optional[str] = None
    sort_order: int
    created_at: datetime
    updated_at: datetime
    category_obj: Optional[CategoryRead] = None  # Include category information


class PricingCreate(BaseModel):
    service_id: int
    prices: Dict[str, float] = {}


class PricingUpdate(BaseModel):
    prices: Optional[Dict[str, float]] = None


class PricingRead(BaseModel):
    id: int
    service_id: int
    prices: Dict[str, float]
    created_at: datetime
    updated_at: datetime


class MembershipCreate(MembershipBase):
    pass


class MembershipUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    discount_percentage: Optional[float] = None
    duration_months: Optional[int] = None


class MembershipRead(MembershipBase):
    id: int
    created_at: datetime
    updated_at: datetime


class MediaCreate(MediaBase):
    pass


class MediaUpdate(BaseModel):
    filename: Optional[str] = None
    description: Optional[str] = None


class MediaRead(MediaBase):
    id: int
    created_at: datetime
    updated_at: datetime
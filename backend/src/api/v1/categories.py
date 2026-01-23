from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from sqlmodel import Session, select
from ...database import get_session
from ...models.database_models import Category, CategoryCreate, CategoryUpdate, CategoryRead
from ...services.service_catalog_service import ServiceCatalogService

router = APIRouter()
service_catalog_service = ServiceCatalogService()

@router.get("/categories", response_model=List[CategoryRead])
async def get_categories(
    include_inactive: bool = False,
    parent_id: Optional[int] = None,
    session: Session = Depends(get_session)
):
    """
    Get all categories, optionally filtered by parent_id
    """
    try:
        # Build query based on filters
        query = select(Category)

        if not include_inactive:
            query = query.where(Category.is_active == True)

        if parent_id is not None:
            query = query.where(Category.parent_id == parent_id)
        else:
            # If parent_id is None, get root categories (those without parents)
            query = query.where(Category.parent_id.is_(None))

        query = query.order_by(Category.sort_order, Category.name)

        categories = session.exec(query).all()
        return categories
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve categories: {str(e)}")


@router.get("/categories/hierarchy")
async def get_categories_hierarchy(session: Session = Depends(get_session)):
    """
    Get all categories in hierarchical format (root categories with their children)
    """
    try:
        # Get all categories
        all_categories = session.exec(
            select(Category).order_by(Category.sort_order, Category.name)
        ).all()

        # Build the hierarchy - root categories with their subcategories
        root_categories = []
        subcategories_by_parent = {}

        # Group subcategories by their parent
        for category in all_categories:
            # Convert to dictionary format
            category_dict = {
                "id": category.id,
                "name": category.name,
                "slug": category.slug,
                "description": category.description,
                "parent_id": category.parent_id,
                "is_active": category.is_active,
                "sort_order": category.sort_order,
                "created_at": category.created_at.isoformat() if category.created_at else None,
                "updated_at": category.updated_at.isoformat() if category.updated_at else None,
            }

            parent_id = category.parent_id
            if parent_id is not None:
                if parent_id not in subcategories_by_parent:
                    subcategories_by_parent[parent_id] = []
                subcategories_by_parent[parent_id].append(category_dict)
            else:
                # This is a root category (has no parent)
                root_categories.append(category_dict)

        # Attach subcategories to their root categories
        for root_category in root_categories:
            parent_id = root_category["id"]
            if parent_id in subcategories_by_parent:
                root_category["children"] = subcategories_by_parent[parent_id]
            else:
                root_category["children"] = []

        return {"status": "success", "data": root_categories}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve category hierarchy: {str(e)}")


@router.get("/categories/{category_id}", response_model=CategoryRead)
async def get_category_by_id(category_id: int, session: Session = Depends(get_session)):
    """
    Get a specific category by ID
    """
    try:
        category = session.get(Category, category_id)
        if not category:
            raise HTTPException(status_code=404, detail=f"Category with ID {category_id} not found")

        return category
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve category: {str(e)}")


@router.post("/categories", response_model=CategoryRead)
async def create_category(
    category_data: CategoryCreate,
    session: Session = Depends(get_session)
):
    """
    Create a new category
    """
    try:
        # Check if category with this slug already exists
        existing_category = session.exec(
            select(Category).where(Category.slug == category_data.slug)
        ).first()

        if existing_category:
            raise HTTPException(status_code=400, detail="Category with this slug already exists")

        # Check if parent category exists if parent_id is provided
        if category_data.parent_id:
            parent_category = session.get(Category, category_data.parent_id)
            if not parent_category:
                raise HTTPException(status_code=404, detail="Parent category not found")

        category = Category(
            name=category_data.name,
            slug=category_data.slug,
            description=category_data.description,
            is_active=category_data.is_active,
            parent_id=category_data.parent_id,
            sort_order=category_data.sort_order
        )

        session.add(category)
        session.commit()
        session.refresh(category)

        return category
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create category: {str(e)}")


@router.put("/categories/{category_id}", response_model=CategoryRead)
async def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    session: Session = Depends(get_session)
):
    """
    Update an existing category
    """
    try:
        category = session.get(Category, category_id)
        if not category:
            raise HTTPException(status_code=404, detail=f"Category with ID {category_id} not found")

        # Update fields if provided
        update_data = category_data.dict(exclude_unset=True)

        # If trying to update slug, check if it already exists
        if 'slug' in update_data:
            existing_category = session.exec(
                select(Category).where(
                    Category.slug == update_data['slug'],
                    Category.id != category_id
                )
            ).first()

            if existing_category:
                raise HTTPException(status_code=400, detail="Category with this slug already exists")

        # If updating parent_id, check if parent exists
        if 'parent_id' in update_data and update_data['parent_id'] is not None:
            parent_category = session.get(Category, update_data['parent_id'])
            if not parent_category:
                raise HTTPException(status_code=404, detail="Parent category not found")

        # Update the category
        for field, value in update_data.items():
            setattr(category, field, value)

        session.add(category)
        session.commit()
        session.refresh(category)

        return category
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update category: {str(e)}")


@router.delete("/categories/{category_id}")
async def delete_category(category_id: int, session: Session = Depends(get_session)):
    """
    Delete a category (soft delete by deactivating)
    """
    try:
        category = session.get(Category, category_id)
        if not category:
            raise HTTPException(status_code=404, detail=f"Category with ID {category_id} not found")

        # Check if category has active subcategories
        subcategories = session.exec(
            select(Category).where(
                Category.parent_id == category_id,
                Category.is_active == True
            )
        ).all()

        if subcategories:
            raise HTTPException(
                status_code=400,
                detail="Cannot delete category with active subcategories. Please deactivate or move subcategories first."
            )

        # Check if category has active services
        from ...models.database_models import Service
        services = session.exec(
            select(Service).where(
                Service.category_id == category_id,
                Service.is_active == True
            )
        ).all()

        if services:
            raise HTTPException(
                status_code=400,
                detail="Cannot delete category with active services. Please reassign services first."
            )

        # Soft delete by setting is_active to False
        category.is_active = False
        session.add(category)
        session.commit()

        return {"status": "success", "message": "Category deactivated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete category: {str(e)}")
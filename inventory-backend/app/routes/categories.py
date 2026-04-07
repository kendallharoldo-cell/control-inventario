from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models import Category, Product
from app.schemas import CategoryCreate, CategoryUpdate, CategoryResponse
from app.auth import get_current_user
from app.models import User as UserModel
from typing import List

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.get("", response_model=List[CategoryResponse])
async def list_categories(current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Category, func.count(Product.id).label("product_count"))
        .outerjoin(Product, Product.category_id == Category.id)
        .group_by(Category.id)
        .order_by(Category.name)
    )
    categories = []
    for row in result.all():
        cat = row[0]
        categories.append(CategoryResponse(
            id=cat.id,
            name=cat.name,
            description=cat.description,
            created_at=cat.created_at,
            updated_at=cat.updated_at,
            product_count=row[1],
        ))
    return categories


@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(category_id: int, current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Category).where(Category.id == category_id))
    category = result.scalar_one_or_none()
    if not category:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    count_result = await db.execute(
        select(func.count(Product.id)).where(Product.category_id == category_id)
    )
    product_count = count_result.scalar() or 0
    return CategoryResponse(
        id=category.id,
        name=category.name,
        description=category.description,
        created_at=category.created_at,
        updated_at=category.updated_at,
        product_count=product_count,
    )


@router.post("", response_model=CategoryResponse, status_code=201)
async def create_category(data: CategoryCreate, current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(Category).where(Category.name == data.name))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Ya existe una categoría con ese nombre")
    category = Category(name=data.name, description=data.description)
    db.add(category)
    await db.commit()
    await db.refresh(category)
    return CategoryResponse(
        id=category.id,
        name=category.name,
        description=category.description,
        created_at=category.created_at,
        updated_at=category.updated_at,
        product_count=0,
    )


@router.put("/{category_id}", response_model=CategoryResponse)
async def update_category(category_id: int, data: CategoryUpdate, current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Category).where(Category.id == category_id))
    category = result.scalar_one_or_none()
    if not category:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    category.name = data.name
    category.description = data.description
    await db.commit()
    await db.refresh(category)
    count_result = await db.execute(
        select(func.count(Product.id)).where(Product.category_id == category_id)
    )
    product_count = count_result.scalar() or 0
    return CategoryResponse(
        id=category.id,
        name=category.name,
        description=category.description,
        created_at=category.created_at,
        updated_at=category.updated_at,
        product_count=product_count,
    )


@router.delete("/{category_id}")
async def delete_category(category_id: int, current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Category).where(Category.id == category_id))
    category = result.scalar_one_or_none()
    if not category:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    count_result = await db.execute(
        select(func.count(Product.id)).where(Product.category_id == category_id)
    )
    if (count_result.scalar() or 0) > 0:
        raise HTTPException(status_code=400, detail="No se puede eliminar: tiene productos asociados")
    await db.delete(category)
    await db.commit()
    return {"message": "Categoría eliminada"}

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models import Product, Category, Supplier
from app.schemas import ProductCreate, ProductUpdate, ProductResponse
from app.auth import get_current_user
from app.models import User as UserModel
from typing import List, Optional

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("", response_model=List[ProductResponse])
async def list_products(
    search: Optional[str] = None,
    category_id: Optional[int] = None,
    supplier_id: Optional[int] = None,
    low_stock: Optional[bool] = None,
    current_user: UserModel = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(Product, Category.name.label("cat_name"), Supplier.name.label("sup_name"))
        .outerjoin(Category, Product.category_id == Category.id)
        .outerjoin(Supplier, Product.supplier_id == Supplier.id)
    )
    if search:
        query = query.where(
            (Product.name.ilike(f"%{search}%")) | (Product.sku.ilike(f"%{search}%"))
        )
    if category_id:
        query = query.where(Product.category_id == category_id)
    if supplier_id:
        query = query.where(Product.supplier_id == supplier_id)
    if low_stock:
        query = query.where(Product.stock <= Product.min_stock)
    query = query.order_by(Product.name)
    result = await db.execute(query)
    products = []
    for row in result.all():
        p = row[0]
        products.append(ProductResponse(
            id=p.id,
            name=p.name,
            sku=p.sku,
            description=p.description,
            price=p.price,
            cost=p.cost,
            stock=p.stock,
            min_stock=p.min_stock,
            category_id=p.category_id,
            supplier_id=p.supplier_id,
            created_at=p.created_at,
            updated_at=p.updated_at,
            category_name=row[1],
            supplier_name=row[2],
        ))
    return products


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int, current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Product, Category.name.label("cat_name"), Supplier.name.label("sup_name"))
        .outerjoin(Category, Product.category_id == Category.id)
        .outerjoin(Supplier, Product.supplier_id == Supplier.id)
        .where(Product.id == product_id)
    )
    row = result.one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    p = row[0]
    return ProductResponse(
        id=p.id,
        name=p.name,
        sku=p.sku,
        description=p.description,
        price=p.price,
        cost=p.cost,
        stock=p.stock,
        min_stock=p.min_stock,
        category_id=p.category_id,
        supplier_id=p.supplier_id,
        created_at=p.created_at,
        updated_at=p.updated_at,
        category_name=row[1],
        supplier_name=row[2],
    )


@router.post("", response_model=ProductResponse, status_code=201)
async def create_product(data: ProductCreate, current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(Product).where(Product.sku == data.sku))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Ya existe un producto con ese SKU")
    product = Product(
        name=data.name,
        sku=data.sku,
        description=data.description,
        price=data.price,
        cost=data.cost,
        stock=data.stock,
        min_stock=data.min_stock,
        category_id=data.category_id,
        supplier_id=data.supplier_id,
    )
    db.add(product)
    await db.commit()
    await db.refresh(product)
    cat_name = None
    sup_name = None
    if product.category_id:
        cat = await db.execute(select(Category.name).where(Category.id == product.category_id))
        cat_name = cat.scalar_one_or_none()
    if product.supplier_id:
        sup = await db.execute(select(Supplier.name).where(Supplier.id == product.supplier_id))
        sup_name = sup.scalar_one_or_none()
    return ProductResponse(
        id=product.id,
        name=product.name,
        sku=product.sku,
        description=product.description,
        price=product.price,
        cost=product.cost,
        stock=product.stock,
        min_stock=product.min_stock,
        category_id=product.category_id,
        supplier_id=product.supplier_id,
        created_at=product.created_at,
        updated_at=product.updated_at,
        category_name=cat_name,
        supplier_name=sup_name,
    )


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(product_id: int, data: ProductUpdate, current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    update_data = data.model_dump(exclude_unset=True)
    if "sku" in update_data and update_data["sku"] != product.sku:
        existing = await db.execute(select(Product).where(Product.sku == update_data["sku"]))
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Ya existe un producto con ese SKU")
    for key, value in update_data.items():
        setattr(product, key, value)
    await db.commit()
    await db.refresh(product)
    cat_name = None
    sup_name = None
    if product.category_id:
        cat = await db.execute(select(Category.name).where(Category.id == product.category_id))
        cat_name = cat.scalar_one_or_none()
    if product.supplier_id:
        sup = await db.execute(select(Supplier.name).where(Supplier.id == product.supplier_id))
        sup_name = sup.scalar_one_or_none()
    return ProductResponse(
        id=product.id,
        name=product.name,
        sku=product.sku,
        description=product.description,
        price=product.price,
        cost=product.cost,
        stock=product.stock,
        min_stock=product.min_stock,
        category_id=product.category_id,
        supplier_id=product.supplier_id,
        created_at=product.created_at,
        updated_at=product.updated_at,
        category_name=cat_name,
        supplier_name=sup_name,
    )


@router.delete("/{product_id}")
async def delete_product(product_id: int, current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    await db.delete(product)
    await db.commit()
    return {"message": "Producto eliminado"}

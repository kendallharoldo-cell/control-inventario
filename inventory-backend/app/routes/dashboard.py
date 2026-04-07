from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timezone
from app.database import get_db
from app.models import Product, Category, Supplier, StockMovement, User as UserModel
from app.schemas import DashboardStats, LowStockProduct, RecentMovement
from app.auth import get_current_user
from typing import List

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=DashboardStats)
async def get_stats(current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    total_products = (await db.execute(select(func.count(Product.id)))).scalar() or 0
    total_categories = (await db.execute(select(func.count(Category.id)))).scalar() or 0
    total_suppliers = (await db.execute(select(func.count(Supplier.id)))).scalar() or 0

    stock_value_result = await db.execute(
        select(func.coalesce(func.sum(Product.price * Product.stock), 0))
    )
    total_stock_value = float(stock_value_result.scalar() or 0)

    low_stock_result = await db.execute(
        select(func.count(Product.id)).where(Product.stock <= Product.min_stock)
    )
    low_stock_count = low_stock_result.scalar() or 0

    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    movements_today = await db.execute(
        select(func.count(StockMovement.id)).where(StockMovement.created_at >= today_start)
    )
    total_movements_today = movements_today.scalar() or 0

    return DashboardStats(
        total_products=total_products,
        total_categories=total_categories,
        total_suppliers=total_suppliers,
        total_stock_value=total_stock_value,
        low_stock_count=low_stock_count,
        total_movements_today=total_movements_today,
    )


@router.get("/low-stock", response_model=List[LowStockProduct])
async def get_low_stock(current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Product)
        .where(Product.stock <= Product.min_stock)
        .order_by(Product.stock)
        .limit(10)
    )
    products = result.scalars().all()
    return [
        LowStockProduct(
            id=p.id, name=p.name, sku=p.sku, stock=p.stock, min_stock=p.min_stock
        )
        for p in products
    ]


@router.get("/recent-movements", response_model=List[RecentMovement])
async def get_recent_movements(current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(StockMovement, Product.name.label("product_name"))
        .join(Product, StockMovement.product_id == Product.id)
        .order_by(StockMovement.created_at.desc())
        .limit(10)
    )
    movements = []
    for row in result.all():
        m = row[0]
        movements.append(RecentMovement(
            id=m.id,
            product_name=row[1],
            movement_type=m.movement_type,
            quantity=m.quantity,
            created_at=m.created_at,
        ))
    return movements

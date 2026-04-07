from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import StockMovement, Product, User as UserModel
from app.schemas import MovementCreate, MovementResponse
from app.auth import get_current_user
from typing import List

router = APIRouter(prefix="/api/movements", tags=["movements"])


@router.get("", response_model=List[MovementResponse])
async def list_movements(
    product_id: int | None = None,
    movement_type: str | None = None,
    current_user: UserModel = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(StockMovement, Product.name.label("product_name"))
        .join(Product, StockMovement.product_id == Product.id)
    )
    if product_id:
        query = query.where(StockMovement.product_id == product_id)
    if movement_type:
        query = query.where(StockMovement.movement_type == movement_type)
    query = query.order_by(StockMovement.created_at.desc())
    result = await db.execute(query)
    movements = []
    for row in result.all():
        m = row[0]
        movements.append(MovementResponse(
            id=m.id,
            product_id=m.product_id,
            movement_type=m.movement_type,
            quantity=m.quantity,
            notes=m.notes,
            created_at=m.created_at,
            product_name=row[1],
        ))
    return movements


@router.post("", response_model=MovementResponse, status_code=201)
async def create_movement(data: MovementCreate, current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if data.movement_type not in ("entrada", "salida"):
        raise HTTPException(status_code=400, detail="Tipo de movimiento inválido. Use 'entrada' o 'salida'")
    if data.quantity <= 0:
        raise HTTPException(status_code=400, detail="La cantidad debe ser mayor a 0")

    result = await db.execute(select(Product).where(Product.id == data.product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    if data.movement_type == "salida" and product.stock < data.quantity:
        raise HTTPException(
            status_code=400,
            detail=f"Stock insuficiente. Stock actual: {product.stock}"
        )

    if data.movement_type == "entrada":
        product.stock += data.quantity
    else:
        product.stock -= data.quantity

    movement = StockMovement(
        product_id=data.product_id,
        movement_type=data.movement_type,
        quantity=data.quantity,
        notes=data.notes,
    )
    db.add(movement)
    await db.commit()
    await db.refresh(movement)

    return MovementResponse(
        id=movement.id,
        product_id=movement.product_id,
        movement_type=movement.movement_type,
        quantity=movement.quantity,
        notes=movement.notes,
        created_at=movement.created_at,
        product_name=product.name,
    )

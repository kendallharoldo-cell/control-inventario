from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models import Supplier, Product
from app.schemas import SupplierCreate, SupplierUpdate, SupplierResponse
from app.auth import get_current_user
from app.models import User as UserModel
from typing import List

router = APIRouter(prefix="/api/suppliers", tags=["suppliers"])


@router.get("", response_model=List[SupplierResponse])
async def list_suppliers(current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Supplier, func.count(Product.id).label("product_count"))
        .outerjoin(Product, Product.supplier_id == Supplier.id)
        .group_by(Supplier.id)
        .order_by(Supplier.name)
    )
    suppliers = []
    for row in result.all():
        sup = row[0]
        suppliers.append(SupplierResponse(
            id=sup.id,
            name=sup.name,
            contact=sup.contact,
            email=sup.email,
            phone=sup.phone,
            address=sup.address,
            created_at=sup.created_at,
            updated_at=sup.updated_at,
            product_count=row[1],
        ))
    return suppliers


@router.get("/{supplier_id}", response_model=SupplierResponse)
async def get_supplier(supplier_id: int, current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Supplier).where(Supplier.id == supplier_id))
    supplier = result.scalar_one_or_none()
    if not supplier:
        raise HTTPException(status_code=404, detail="Proveedor no encontrado")
    count_result = await db.execute(
        select(func.count(Product.id)).where(Product.supplier_id == supplier_id)
    )
    product_count = count_result.scalar() or 0
    return SupplierResponse(
        id=supplier.id,
        name=supplier.name,
        contact=supplier.contact,
        email=supplier.email,
        phone=supplier.phone,
        address=supplier.address,
        created_at=supplier.created_at,
        updated_at=supplier.updated_at,
        product_count=product_count,
    )


@router.post("", response_model=SupplierResponse, status_code=201)
async def create_supplier(data: SupplierCreate, current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    supplier = Supplier(
        name=data.name,
        contact=data.contact,
        email=data.email,
        phone=data.phone,
        address=data.address,
    )
    db.add(supplier)
    await db.commit()
    await db.refresh(supplier)
    return SupplierResponse(
        id=supplier.id,
        name=supplier.name,
        contact=supplier.contact,
        email=supplier.email,
        phone=supplier.phone,
        address=supplier.address,
        created_at=supplier.created_at,
        updated_at=supplier.updated_at,
        product_count=0,
    )


@router.put("/{supplier_id}", response_model=SupplierResponse)
async def update_supplier(supplier_id: int, data: SupplierUpdate, current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Supplier).where(Supplier.id == supplier_id))
    supplier = result.scalar_one_or_none()
    if not supplier:
        raise HTTPException(status_code=404, detail="Proveedor no encontrado")
    supplier.name = data.name
    supplier.contact = data.contact
    supplier.email = data.email
    supplier.phone = data.phone
    supplier.address = data.address
    await db.commit()
    await db.refresh(supplier)
    count_result = await db.execute(
        select(func.count(Product.id)).where(Product.supplier_id == supplier_id)
    )
    product_count = count_result.scalar() or 0
    return SupplierResponse(
        id=supplier.id,
        name=supplier.name,
        contact=supplier.contact,
        email=supplier.email,
        phone=supplier.phone,
        address=supplier.address,
        created_at=supplier.created_at,
        updated_at=supplier.updated_at,
        product_count=product_count,
    )


@router.delete("/{supplier_id}")
async def delete_supplier(supplier_id: int, current_user: UserModel = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Supplier).where(Supplier.id == supplier_id))
    supplier = result.scalar_one_or_none()
    if not supplier:
        raise HTTPException(status_code=404, detail="Proveedor no encontrado")
    count_result = await db.execute(
        select(func.count(Product.id)).where(Product.supplier_id == supplier_id)
    )
    if (count_result.scalar() or 0) > 0:
        raise HTTPException(status_code=400, detail="No se puede eliminar: tiene productos asociados")
    await db.delete(supplier)
    await db.commit()
    return {"message": "Proveedor eliminado"}

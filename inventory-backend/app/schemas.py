from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# Category schemas
class CategoryBase(BaseModel):
    name: str
    description: Optional[str] = None

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(CategoryBase):
    pass

class CategoryResponse(CategoryBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    product_count: int = 0

    class Config:
        from_attributes = True


# Supplier schemas
class SupplierBase(BaseModel):
    name: str
    contact: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None

class SupplierCreate(SupplierBase):
    pass

class SupplierUpdate(SupplierBase):
    pass

class SupplierResponse(SupplierBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    product_count: int = 0

    class Config:
        from_attributes = True


# Product schemas
class ProductBase(BaseModel):
    name: str
    sku: str
    description: Optional[str] = None
    price: float = 0.0
    cost: float = 0.0
    stock: int = 0
    min_stock: int = 0
    category_id: Optional[int] = None
    supplier_id: Optional[int] = None

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    sku: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    cost: Optional[float] = None
    stock: Optional[int] = None
    min_stock: Optional[int] = None
    category_id: Optional[int] = None
    supplier_id: Optional[int] = None

class ProductResponse(ProductBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    category_name: Optional[str] = None
    supplier_name: Optional[str] = None

    class Config:
        from_attributes = True


# Stock Movement schemas
class MovementBase(BaseModel):
    product_id: int
    movement_type: str
    quantity: int
    notes: Optional[str] = None

class MovementCreate(MovementBase):
    pass

class MovementResponse(MovementBase):
    id: int
    created_at: Optional[datetime] = None
    product_name: Optional[str] = None

    class Config:
        from_attributes = True


# Dashboard schemas
class DashboardStats(BaseModel):
    total_products: int
    total_categories: int
    total_suppliers: int
    total_stock_value: float
    low_stock_count: int
    total_movements_today: int

class LowStockProduct(BaseModel):
    id: int
    name: str
    sku: str
    stock: int
    min_stock: int

class RecentMovement(BaseModel):
    id: int
    product_name: str
    movement_type: str
    quantity: int
    created_at: Optional[datetime] = None

from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class ProductBase(BaseModel):
    name: str
    sku: str
    description: Optional[str] = None
    unit_of_measure: str = "units"
    category: Optional[str] = None
    sales_price: float = 0.0
    reorder_point: float = 0.0
    safety_stock: float = 0.0
    is_active: bool = True


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    sku: Optional[str] = None
    description: Optional[str] = None
    unit_of_measure: Optional[str] = None
    category: Optional[str] = None
    sales_price: Optional[float] = None
    reorder_point: Optional[float] = None
    safety_stock: Optional[float] = None
    is_active: Optional[bool] = None


class ProductResponse(ProductBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class RawMaterialBase(BaseModel):
    name: str
    sku: str
    description: Optional[str] = None
    unit_of_measure: str = "units"
    category: Optional[str] = None
    unit_cost: float = 0.0
    reorder_point: float = 0.0
    safety_stock: float = 0.0
    is_active: bool = True


class RawMaterialCreate(RawMaterialBase):
    pass


class RawMaterialUpdate(BaseModel):
    name: Optional[str] = None
    sku: Optional[str] = None
    description: Optional[str] = None
    unit_of_measure: Optional[str] = None
    category: Optional[str] = None
    unit_cost: Optional[float] = None
    reorder_point: Optional[float] = None
    safety_stock: Optional[float] = None
    is_active: Optional[bool] = None


class RawMaterialResponse(RawMaterialBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

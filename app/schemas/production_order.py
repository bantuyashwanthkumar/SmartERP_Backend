from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List
from datetime import datetime


class ProductionOrderMaterialBase(BaseModel):
    raw_material_id: int
    raw_material_name: Optional[str] = None
    quantity_required: float


class ProductionOrderMaterialCreate(ProductionOrderMaterialBase):
    pass


class ProductionOrderMaterialResponse(ProductionOrderMaterialBase):
    id: int
    production_order_id: int
    quantity_issued: float

    model_config = ConfigDict(from_attributes=True)


class ProductionOrderBase(BaseModel):
    product_id: int
    product_name: Optional[str] = None
    quantity_planned: float = Field(gt=0)
    sales_order_number: Optional[str] = None
    status: str = "PLANNED"
    notes: Optional[str] = None


class ProductionOrderCreate(ProductionOrderBase):
    materials: List[ProductionOrderMaterialCreate] = []


class ProductionOrderUpdate(BaseModel):
    product_name: Optional[str] = None
    quantity_planned: Optional[float] = None
    status: Optional[str] = None
    notes: Optional[str] = None


class ProductionOrderResponse(ProductionOrderBase):
    id: int
    order_number: str
    quantity_produced: float
    start_date: Optional[datetime] = None
    completion_date: Optional[datetime] = None
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    materials: List[ProductionOrderMaterialResponse] = []

    model_config = ConfigDict(from_attributes=True)


class ProductionAction(BaseModel):
    notes: Optional[str] = None
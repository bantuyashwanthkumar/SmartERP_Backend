from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime


class PurchaseOrderLineBase(BaseModel):
    material_id: Optional[int] = None
    material_name: Optional[str] = None
    quantity: float
    unit_price: float = 0.0


class PurchaseOrderLineCreate(PurchaseOrderLineBase):
    pass


class PurchaseOrderLineResponse(PurchaseOrderLineBase):
    id: int
    purchase_order_id: int
    line_total: float
    received_quantity: float

    model_config = ConfigDict(from_attributes=True)


class PurchaseOrderBase(BaseModel):
    supplier_id: Optional[int] = None
    supplier_name: Optional[str] = None
    expected_delivery: Optional[datetime] = None
    notes: Optional[str] = None


class PurchaseOrderCreate(PurchaseOrderBase):
    requisition_id: Optional[int] = None
    lines: List[PurchaseOrderLineCreate] = []


class PurchaseOrderUpdate(BaseModel):
    supplier_name: Optional[str] = None
    expected_delivery: Optional[datetime] = None
    notes: Optional[str] = None


class PurchaseOrderResponse(PurchaseOrderBase):
    id: int
    order_number: str
    requisition_id: Optional[int] = None
    status: str
    total_amount: float
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    lines: List[PurchaseOrderLineResponse] = []

    model_config = ConfigDict(from_attributes=True)


class OrderAction(BaseModel):
    notes: Optional[str] = None
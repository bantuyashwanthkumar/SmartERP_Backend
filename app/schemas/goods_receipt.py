from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime


class GoodsReceiptLineBase(BaseModel):
    material_id: Optional[int] = None
    material_name: Optional[str] = None
    quantity_received: float
    quantity_accepted: float = 0.0
    quantity_rejected: float = 0.0


class GoodsReceiptLineCreate(GoodsReceiptLineBase):
    pass


class GoodsReceiptLineResponse(GoodsReceiptLineBase):
    id: int
    receipt_id: int

    model_config = ConfigDict(from_attributes=True)


class GoodsReceiptBase(BaseModel):
    purchase_order_id: int
    warehouse_id: int
    notes: Optional[str] = None


class GoodsReceiptCreate(GoodsReceiptBase):
    lines: List[GoodsReceiptLineCreate] = []


class GoodsReceiptResponse(GoodsReceiptBase):
    id: int
    receipt_number: str
    status: str
    received_by: Optional[int] = None
    received_by_name: Optional[str] = None
    received_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    lines: List[GoodsReceiptLineResponse] = []

    model_config = ConfigDict(from_attributes=True)
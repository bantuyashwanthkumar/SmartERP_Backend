from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class InventoryBase(BaseModel):
    product_id: Optional[int] = None
    raw_material_id: Optional[int] = None
    warehouse_id: int
    location: str = "A-01"
    quantity_on_hand: float = 0.0
    quantity_reserved: float = 0.0


class InventoryCreate(InventoryBase):
    pass


class InventoryUpdate(BaseModel):
    quantity_on_hand: Optional[float] = None
    quantity_reserved: Optional[float] = None
    location: Optional[str] = None


class InventoryResponse(InventoryBase):
    id: int
    quantity_available: float
    last_movement_date: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class InventoryAdjust(BaseModel):
    inventory_id: int
    adjustment_type: str  # IN, OUT, ADJUST
    quantity: float
    reference_type: Optional[str] = None
    reference_id: Optional[int] = None
    notes: Optional[str] = None


class InventoryTransactionResponse(BaseModel):
    id: int
    inventory_id: int
    transaction_type: str
    quantity: float
    reference_type: Optional[str] = None
    reference_id: Optional[int] = None
    notes: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
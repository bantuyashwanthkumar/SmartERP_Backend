from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List
from datetime import datetime


class PurchaseRequisitionLineBase(BaseModel):
    material_id: Optional[int] = None
    material_name: Optional[str] = None
    quantity: float
    estimated_unit_cost: float = 0.0


class PurchaseRequisitionLineCreate(PurchaseRequisitionLineBase):
    pass


class PurchaseRequisitionLineResponse(PurchaseRequisitionLineBase):
    id: int
    requisition_id: int
    line_total: float

    model_config = ConfigDict(from_attributes=True)


class PurchaseRequisitionBase(BaseModel):
    material_id: Optional[int] = None
    material_name: Optional[str] = None
    quantity: float = Field(gt=0)
    estimated_cost: float = 0.0
    required_date: Optional[datetime] = None
    reason: Optional[str] = None
    production_order_number: Optional[str] = None


class PurchaseRequisitionCreate(PurchaseRequisitionBase):
    lines: List[PurchaseRequisitionLineCreate] = []


class PurchaseRequisitionUpdate(BaseModel):
    material_name: Optional[str] = None
    quantity: Optional[float] = None
    required_date: Optional[datetime] = None
    reason: Optional[str] = None


class PurchaseRequisitionResponse(PurchaseRequisitionBase):
    id: int
    requisition_number: str
    status: str
    requested_by: Optional[int] = None
    requested_by_name: Optional[str] = None
    approved_by: Optional[int] = None
    approved_by_name: Optional[str] = None
    approved_at: Optional[datetime] = None
    approver_comments: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    lines: List[PurchaseRequisitionLineResponse] = []

    model_config = ConfigDict(from_attributes=True)


class RequisitionAction(BaseModel):
    approver_comments: Optional[str] = None
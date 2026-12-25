from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List
from datetime import date, datetime


class SalesOrderLineBase(BaseModel):
    product_id: int
    quantity: float = Field(gt=0)
    unit_price: float = 0.0


class SalesOrderLineCreate(SalesOrderLineBase):
    # Falls back to the product's sales price when omitted
    unit_price: Optional[float] = Field(default=None, ge=0)


class SalesOrderLineResponse(SalesOrderLineBase):
    id: int
    sales_order_id: int
    line_total: float

    model_config = ConfigDict(from_attributes=True)


class SalesOrderBase(BaseModel):
    customer_name: str
    customer_email: Optional[str] = None
    status: str = "CREATED"
    due_date: Optional[date] = None
    notes: Optional[str] = None


class SalesOrderCreate(SalesOrderBase):
    lines: List[SalesOrderLineCreate] = []


class SalesOrderUpdate(BaseModel):
    customer_name: Optional[str] = None
    customer_email: Optional[str] = None
    status: Optional[str] = None
    due_date: Optional[date] = None
    notes: Optional[str] = None


class SalesOrderResponse(SalesOrderBase):
    id: int
    order_number: str
    total_amount: float
    created_at: datetime
    updated_at: Optional[datetime] = None
    lines: List[SalesOrderLineResponse] = []

    model_config = ConfigDict(from_attributes=True)
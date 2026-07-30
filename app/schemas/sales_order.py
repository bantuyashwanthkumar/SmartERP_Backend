from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime


class SalesOrderLineBase(BaseModel):
    product_id: int
    quantity: float
    unit_price: float = 0.0


class SalesOrderLineCreate(SalesOrderLineBase):
    pass


class SalesOrderLineResponse(SalesOrderLineBase):
    id: int
    sales_order_id: int
    line_total: float

    model_config = ConfigDict(from_attributes=True)


class SalesOrderBase(BaseModel):
    customer_name: str
    customer_email: Optional[str] = None
    status: str = "CREATED"
    notes: Optional[str] = None


class SalesOrderCreate(SalesOrderBase):
    lines: List[SalesOrderLineCreate] = []


class SalesOrderUpdate(BaseModel):
    customer_name: Optional[str] = None
    customer_email: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None


class SalesOrderResponse(SalesOrderBase):
    id: int
    order_number: str
    total_amount: float
    created_at: datetime
    updated_at: Optional[datetime] = None
    lines: List[SalesOrderLineResponse] = []

    model_config = ConfigDict(from_attributes=True)
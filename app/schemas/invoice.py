from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class InvoiceBase(BaseModel):
    customer_name: str
    sales_order_id: Optional[int] = None
    invoice_type: str = "SALES"
    total_amount: float = 0.0
    status: str = "DRAFT"
    due_date: Optional[datetime] = None
    notes: Optional[str] = None


class InvoiceCreate(InvoiceBase):
    pass


class InvoiceUpdate(BaseModel):
    customer_name: Optional[str] = None
    status: Optional[str] = None
    due_date: Optional[datetime] = None
    notes: Optional[str] = None


class InvoiceResponse(InvoiceBase):
    id: int
    invoice_number: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class PaymentBase(BaseModel):
    invoice_id: int
    amount: float
    payment_method: Optional[str] = None
    reference_number: Optional[str] = None
    notes: Optional[str] = None


class PaymentCreate(PaymentBase):
    pass


class PaymentResponse(PaymentBase):
    id: int
    payment_date: datetime

    model_config = ConfigDict(from_attributes=True)
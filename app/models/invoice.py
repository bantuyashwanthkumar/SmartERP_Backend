from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    invoice_number = Column(String, unique=True, index=True, nullable=False)
    sales_order_id = Column(Integer, ForeignKey("sales_orders.id"), nullable=True)
    customer_name = Column(String, nullable=False)
    invoice_type = Column(String, default="SALES")  # SALES, PURCHASE
    total_amount = Column(Float, default=0.0)
    status = Column(String, default="DRAFT")  # DRAFT, SENT, PAID, OVERDUE, CANCELLED
    due_date = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    sales_order = relationship("SalesOrder", back_populates="invoice")
    payments = relationship("Payment", back_populates="invoice")

    @property
    def paid_amount(self) -> float:
        return sum(payment.amount for payment in self.payments)

    @property
    def reference_number(self):
        return self.sales_order.order_number if self.sales_order else self.notes

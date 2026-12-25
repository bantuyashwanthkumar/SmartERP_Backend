from sqlalchemy import Column, Date, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class SalesOrder(Base):
    __tablename__ = "sales_orders"

    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String, unique=True, index=True, nullable=False)
    customer_name = Column(String, nullable=False)
    customer_email = Column(String, nullable=True)
    status = Column(String, default="CREATED")  # CREATED, CONFIRMED, ALLOCATED, PICKED, PACKED, SHIPPED, INVOICED, CANCELLED
    total_amount = Column(Float, default=0.0)
    due_date = Column(Date, nullable=True)
    notes = Column(Text, nullable=True)
    created_by = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    lines = relationship("SalesOrderLine", back_populates="order", cascade="all, delete-orphan")
    invoice = relationship("Invoice", back_populates="sales_order", uselist=False)
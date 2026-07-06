from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String, unique=True, index=True, nullable=False)
    requisition_id = Column(Integer, nullable=True)
    supplier_id = Column(Integer, nullable=True)
    supplier_name = Column(String, nullable=True)
    status = Column(String, default="DRAFT")  # DRAFT, SENT, CONFIRMED, SHIPPED, RECEIVED, CANCELLED
    total_amount = Column(Float, default=0.0)
    expected_delivery = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    created_by = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    lines = relationship("PurchaseOrderLine", back_populates="order", cascade="all, delete-orphan")
    goods_receipts = relationship("GoodsReceipt", back_populates="purchase_order")
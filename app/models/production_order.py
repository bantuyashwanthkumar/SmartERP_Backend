from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class ProductionOrder(Base):
    __tablename__ = "production_orders"

    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String, unique=True, index=True, nullable=False)
    sales_order_number = Column(String, nullable=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product_name = Column(String, nullable=True)
    quantity_planned = Column(Float, nullable=False)
    quantity_produced = Column(Float, default=0.0)
    status = Column(String, default="PLANNED")  # PLANNED, RELEASED, IN_PROGRESS, COMPLETED, CANCELLED, DELAYED
    start_date = Column(DateTime(timezone=True), nullable=True)
    completion_date = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    created_by = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    materials = relationship("ProductionOrderMaterial", back_populates="order", cascade="all, delete-orphan")
    work_orders = relationship("WorkOrder", back_populates="production_order")
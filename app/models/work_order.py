from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class WorkOrder(Base):
    __tablename__ = "work_orders"

    id = Column(Integer, primary_key=True, index=True)
    work_order_number = Column(String, unique=True, index=True, nullable=False)
    production_order_id = Column(Integer, ForeignKey("production_orders.id"), nullable=False)
    status = Column(String, default="CREATED")  # CREATED, RELEASED, IN_PROGRESS, COMPLETED, CANCELLED
    work_center = Column(String, nullable=True)
    planned_start = Column(DateTime(timezone=True), nullable=True)
    planned_end = Column(DateTime(timezone=True), nullable=True)
    actual_start = Column(DateTime(timezone=True), nullable=True)
    actual_end = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    production_order = relationship("ProductionOrder", back_populates="work_orders")
    quality_checks = relationship("QualityCheck", back_populates="work_order")
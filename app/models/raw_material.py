from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class RawMaterial(Base):
    __tablename__ = "raw_materials"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    sku = Column(String, unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    unit_of_measure = Column(String, default="units")
    category = Column(String, nullable=True)
    unit_cost = Column(Float, default=0.0)
    reorder_point = Column(Float, default=0.0)
    safety_stock = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    inventory_items = relationship("Inventory", back_populates="raw_material")
    bom_components = relationship("BillOfMaterial", back_populates="raw_material")
    production_order_materials = relationship(
        "ProductionOrderMaterial", back_populates="raw_material"
    )
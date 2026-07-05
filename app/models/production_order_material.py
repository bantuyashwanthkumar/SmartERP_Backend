from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.db.session import Base


class ProductionOrderMaterial(Base):
    __tablename__ = "production_order_materials"

    id = Column(Integer, primary_key=True, index=True)
    production_order_id = Column(Integer, ForeignKey("production_orders.id"), nullable=False)
    raw_material_id = Column(Integer, ForeignKey("raw_materials.id"), nullable=False)
    raw_material_name = Column(String, nullable=True)
    quantity_required = Column(Float, nullable=False)
    quantity_issued = Column(Float, default=0.0)

    order = relationship("ProductionOrder", back_populates="materials")
    raw_material = relationship("RawMaterial", back_populates="production_order_materials")
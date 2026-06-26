from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.db.session import Base


class BillOfMaterial(Base):
    __tablename__ = "bills_of_material"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    raw_material_id = Column(Integer, ForeignKey("raw_materials.id"), nullable=False)
    quantity_required = Column(Float, nullable=False)
    unit_of_measure = Column(String, default="units")
    notes = Column(String, nullable=True)

    product = relationship("Product", back_populates="bom_items")
    raw_material = relationship("RawMaterial", back_populates="bom_components")
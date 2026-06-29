from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)
    raw_material_id = Column(
        Integer, ForeignKey("raw_materials.id"), nullable=True
    )
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False)
    location = Column(String, default="A-01")
    quantity_on_hand = Column(Float, default=0.0)
    quantity_reserved = Column(Float, default=0.0)
    last_movement_date = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    product = relationship("Product", back_populates="inventory_items")
    raw_material = relationship("RawMaterial", back_populates="inventory_items")
    warehouse = relationship("Warehouse", back_populates="inventory_items")
    transactions = relationship(
        "InventoryTransaction", back_populates="inventory"
    )

    @property
    def quantity_available(self) -> float:
        return self.quantity_on_hand - self.quantity_reserved
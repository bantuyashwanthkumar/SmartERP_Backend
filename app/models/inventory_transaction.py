from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class InventoryTransaction(Base):
    __tablename__ = "inventory_transactions"

    id = Column(Integer, primary_key=True, index=True)
    inventory_id = Column(
        Integer, ForeignKey("inventory.id"), nullable=False
    )
    transaction_type = Column(String, nullable=False)  # IN, OUT, ADJUST
    quantity = Column(Float, nullable=False)
    reference_type = Column(String, nullable=True)  # sales_order, purchase_order, etc.
    reference_id = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    inventory = relationship("Inventory", back_populates="transactions")
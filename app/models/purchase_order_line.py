from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.db.session import Base


class PurchaseOrderLine(Base):
    __tablename__ = "purchase_order_lines"

    id = Column(Integer, primary_key=True, index=True)
    purchase_order_id = Column(Integer, ForeignKey("purchase_orders.id"), nullable=False)
    material_id = Column(Integer, nullable=True)
    material_name = Column(String, nullable=True)
    quantity = Column(Float, nullable=False)
    unit_price = Column(Float, default=0.0)
    line_total = Column(Float, default=0.0)
    received_quantity = Column(Float, default=0.0)

    order = relationship("PurchaseOrder", back_populates="lines")
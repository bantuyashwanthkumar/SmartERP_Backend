from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.db.session import Base


class PurchaseRequisitionLine(Base):
    __tablename__ = "purchase_requisition_lines"

    id = Column(Integer, primary_key=True, index=True)
    requisition_id = Column(Integer, ForeignKey("purchase_requisitions.id"), nullable=False)
    material_id = Column(Integer, nullable=True)
    material_name = Column(String, nullable=True)
    quantity = Column(Float, nullable=False)
    estimated_unit_cost = Column(Float, default=0.0)
    line_total = Column(Float, default=0.0)

    requisition = relationship("PurchaseRequisition", back_populates="lines")
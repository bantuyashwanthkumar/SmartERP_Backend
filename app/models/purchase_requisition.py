from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import object_session, relationship
from sqlalchemy.sql import func
from app.db.session import Base
from app.models.production_order import ProductionOrder
from app.models.user import user_display_name


class PurchaseRequisition(Base):
    __tablename__ = "purchase_requisitions"

    id = Column(Integer, primary_key=True, index=True)
    requisition_number = Column(String, unique=True, index=True, nullable=False)
    production_order_id = Column(Integer, nullable=True)
    material_id = Column(Integer, nullable=True)
    material_name = Column(String, nullable=True)
    quantity = Column(Float, nullable=False)
    estimated_cost = Column(Float, default=0.0)
    required_date = Column(DateTime(timezone=True), nullable=True)
    reason = Column(Text, nullable=True)
    status = Column(String, default="PENDING_APPROVAL")  # PENDING_APPROVAL, APPROVED, REJECTED, CONVERTED
    requested_by = Column(Integer, nullable=True)
    approved_by = Column(Integer, nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    approver_comments = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    lines = relationship("PurchaseRequisitionLine", back_populates="requisition", cascade="all, delete-orphan")

    @property
    def requested_by_name(self):
        return user_display_name(self, self.requested_by)

    @property
    def approved_by_name(self):
        return user_display_name(self, self.approved_by)

    @property
    def production_order_number(self):
        session = object_session(self)
        if session is None or self.production_order_id is None:
            return None
        order = session.get(ProductionOrder, self.production_order_id)
        return order.order_number if order else None

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base
from app.models.user import user_display_name


class QualityCheck(Base):
    __tablename__ = "quality_checks"

    id = Column(Integer, primary_key=True, index=True)
    work_order_id = Column(Integer, ForeignKey("work_orders.id"), nullable=False)
    check_type = Column(String, nullable=False)  # IN_PROCESS, FINAL
    status = Column(String, default="PENDING")  # PENDING, PASSED, FAILED
    checked_by = Column(Integer, nullable=True)
    checked_at = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    work_order = relationship("WorkOrder", back_populates="quality_checks")

    @property
    def checked_by_name(self):
        return user_display_name(self, self.checked_by)

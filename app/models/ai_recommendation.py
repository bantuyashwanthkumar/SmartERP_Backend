from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base
from app.models.user import user_display_name


class AIRecommendation(Base):
    __tablename__ = "ai_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("ai_conversations.id"), nullable=False)
    recommendation_type = Column(String, nullable=False)  # create_requisition, create_po, etc.
    action_description = Column(Text, nullable=False)
    parameters = Column(Text, nullable=True)  # JSON string
    status = Column(String, default="PENDING")  # PENDING, APPROVED, REJECTED, EXECUTED
    approved_by = Column(Integer, nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    executed = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    conversation = relationship("AIConversation", back_populates="recommendations")

    @property
    def approved_by_name(self):
        return user_display_name(self, self.approved_by)

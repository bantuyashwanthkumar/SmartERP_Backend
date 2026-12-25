from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime


class AIAskRequest(BaseModel):
    question: str


class AIRecommendationResponse(BaseModel):
    id: int
    conversation_id: int
    recommendation_type: str
    action_description: str
    parameters: Optional[str] = None
    status: str
    approved_by_name: Optional[str] = None
    approved_at: Optional[datetime] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AIActionRequest(BaseModel):
    recommendation_id: int
    approved: bool
    approver_comments: Optional[str] = None


class AIConversationResponse(BaseModel):
    id: int
    question: str
    answer: Optional[str] = None
    intent: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
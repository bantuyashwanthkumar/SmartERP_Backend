from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.ai_service import AIService
from app.schemas.ai import AIAskRequest, AIActionRequest, AIConversationResponse, AIRecommendationResponse
from app.core.dependencies import get_current_user

router = APIRouter()


@router.post("/ask")
def ask_ai(
    request: AIAskRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = AIService(db)
    return service.ask(request, user_id=current_user.id)


@router.get("/conversations", response_model=list[AIConversationResponse])
def get_conversations(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = AIService(db)
    return service.get_conversations(current_user.id, skip=skip, limit=limit)


@router.get("/recommendations", response_model=list[AIRecommendationResponse])
def get_recommendations(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = AIService(db)
    return service.get_recommendations(current_user.id, skip=skip, limit=limit)


@router.post("/recommendations/{recommendation_id}/approve", response_model=AIRecommendationResponse)
def approve_recommendation(
    recommendation_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = AIService(db)
    return service.approve_recommendation(recommendation_id, current_user)


@router.post("/recommendations/{recommendation_id}/reject", response_model=AIRecommendationResponse)
def reject_recommendation(
    recommendation_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = AIService(db)
    return service.reject_recommendation(recommendation_id, current_user)
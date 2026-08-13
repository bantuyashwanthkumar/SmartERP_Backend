from fastapi import HTTPException, status
from app.models.ai_conversation import AIConversation
from app.models.ai_recommendation import AIRecommendation
from app.schemas.ai import AIAskRequest, AIActionRequest
import uuid
from datetime import datetime


class AIService:
    def __init__(self, db):
        self.db = db

    def ask(self, request: AIAskRequest, user_id: int = None):
        question = request.question.lower()
        answer = ""
        intent = "general"
        recommendation_type = None
        action_description = None
        parameters = None

        # Simple intent matching
        if "short" in question or "shortage" in question:
            intent = "material_shortage"
            answer = "Based on current inventory levels, here are the materials with potential shortages:\n"
            # Query low stock items
            from app.models.inventory import Inventory
            low_stock = self.db.query(Inventory).filter(Inventory.quantity_on_hand <= 10).all()
            for item in low_stock:
                item_name = item.product.name if item.product else item.raw_material.name if item.raw_material else "Unknown"
                answer += f"- {item_name}: {item.quantity_on_hand} units available\n"
            recommendation_type = "create_requisition"
            action_description = "Create purchase requisitions for short materials"
            parameters = '{"action": "create_requisition_for_short_materials"}'

        elif "delayed" in question and "purchase" in question:
            intent = "delayed_purchase_orders"
            answer = "Checking for delayed purchase orders..."
            from app.models.purchase_order import PurchaseOrder
            delayed = self.db.query(PurchaseOrder).filter(PurchaseOrder.status == "SHIPPED").all()
            answer += f"Found {len(delayed)} orders in shipped status that may be delayed."

        elif "delayed" in question and "production" in question:
            intent = "delayed_production"
            answer = "Checking for delayed production orders..."

        elif "approval" in question:
            intent = "pending_approvals"
            answer = "Checking for pending approvals..."

        elif "supplier" in question and "lead time" in question:
            intent = "supplier_lead_time"
            answer = "Analyzing supplier lead times..."

        else:
            answer = "I can help you with ERP questions about inventory, procurement, production, and approvals. Try asking about material shortages, delayed orders, or pending approvals."

        # Save conversation
        conversation = AIConversation(
            user_id=user_id,
            question=request.question,
            answer=answer,
            intent=intent,
        )
        self.db.add(conversation)
        self.db.commit()
        self.db.refresh(conversation)

        # Create recommendation if applicable
        recommendation = None
        if recommendation_type:
            recommendation = AIRecommendation(
                conversation_id=conversation.id,
                recommendation_type=recommendation_type,
                action_description=action_description or "Review ERP data and take appropriate action",
                parameters=parameters,
                status="PENDING",
            )
            self.db.add(recommendation)
            self.db.commit()
            self.db.refresh(recommendation)

        return {
            "conversation_id": conversation.id,
            "question": conversation.question,
            "answer": conversation.answer,
            "intent": conversation.intent,
            "recommendation": recommendation,
        }

    def get_conversations(self, skip: int = 0, limit: int = 100):
        return self.db.query(AIConversation).offset(skip).limit(limit).all()

    def get_recommendations(self, skip: int = 0, limit: int = 100):
        return self.db.query(AIRecommendation).offset(skip).limit(limit).all()

    def approve_recommendation(self, recommendation_id: int, approver, comments: str = None):
        recommendation = self.db.query(AIRecommendation).filter(AIRecommendation.id == recommendation_id).first()
        if not recommendation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recommendation not found",
            )
        recommendation.status = "APPROVED"
        recommendation.approved_by = approver.id
        recommendation.executed = True
        self.db.commit()
        self.db.refresh(recommendation)
        return recommendation

    def reject_recommendation(self, recommendation_id: int, approver, comments: str = None):
        recommendation = self.db.query(AIRecommendation).filter(AIRecommendation.id == recommendation_id).first()
        if not recommendation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recommendation not found",
            )
        recommendation.status = "REJECTED"
        recommendation.approved_by = approver.id
        self.db.commit()
        self.db.refresh(recommendation)
        return recommendation
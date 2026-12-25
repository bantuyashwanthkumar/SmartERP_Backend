from fastapi import HTTPException, status
from app.models.ai_conversation import AIConversation
from app.models.ai_recommendation import AIRecommendation
from app.schemas.ai import AIAskRequest, AIActionRequest
from app.core.exceptions import BusinessRuleError, UnauthorizedError
from app.models.audit_log import AuditLog
from app.models.raw_material import RawMaterial
from app.schemas.ai import AIRecommendationResponse
from app.schemas.purchase_requisition import PurchaseRequisitionCreate
from app.services.inventory_service import InventoryService
from app.services.procurement_service import ProcurementService
import json
from datetime import datetime, timezone

REQUISITION_ROLES = ["ADMIN", "PRODUCTION_PLANNER", "PURCHASE_MANAGER", "BUYER"]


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
        if "short" in question or "run out" in question or "low stock" in question:
            intent = "material_shortage"
            stock = InventoryService(self.db)
            items = []
            answer = ""
            for material in self.db.query(RawMaterial).filter(RawMaterial.is_active.is_(True)).all():
                available = stock.get_available_quantity(material.id)
                if available <= (material.safety_stock or 0):
                    target = max(material.reorder_point or 0, material.safety_stock or 0)
                    answer += f"- {material.name}: {available:g} {material.unit_of_measure} available\n"
                    if target > available:
                        items.append({"material_id": material.id, "quantity": target - available})
            if answer:
                answer = "These raw materials are at or below safety stock:\n" + answer
            else:
                answer = "No raw materials are at or below safety stock."
            if items:
                recommendation_type = "create_requisition"
                action_description = f"Create purchase requisitions for {len(items)} short material(s)"
                parameters = json.dumps({"items": items})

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
            "recommendation": (
                AIRecommendationResponse.model_validate(recommendation) if recommendation else None
            ),
        }

    def get_conversations(self, user_id: int, skip: int = 0, limit: int = 100):
        return (
            self.db.query(AIConversation)
            .filter(AIConversation.user_id == user_id)
            .order_by(AIConversation.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_recommendations(self, user_id: int, skip: int = 0, limit: int = 100):
        return (
            self.db.query(AIRecommendation)
            .join(AIConversation)
            .filter(AIConversation.user_id == user_id)
            .order_by(AIRecommendation.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def _get_pending_recommendation(self, recommendation_id: int, reviewer):
        recommendation = self.db.get(AIRecommendation, recommendation_id)
        if not recommendation or recommendation.conversation.user_id != reviewer.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recommendation not found",
            )
        if recommendation.status != "PENDING":
            raise BusinessRuleError("This recommendation has already been reviewed.")
        return recommendation

    def _review(self, recommendation, reviewer, decision: str):
        recommendation.status = decision
        recommendation.approved_by = reviewer.id
        recommendation.approved_at = datetime.now(timezone.utc)
        self.db.add(AuditLog(
            user_id=reviewer.id,
            action=f"AI_RECOMMENDATION_{decision}",
            table_name="ai_recommendations",
            record_id=recommendation.id,
            new_values=recommendation.action_description,
        ))

    def approve_recommendation(self, recommendation_id: int, approver, comments: str = None):
        recommendation = self._get_pending_recommendation(recommendation_id, approver)
        if approver.role not in REQUISITION_ROLES:
            raise UnauthorizedError("Your role cannot create purchase requisitions.")
        items = json.loads(recommendation.parameters or "{}").get("items", [])
        if not items:
            raise BusinessRuleError("This recommendation has no executable action.")

        # Marked reviewed first so the first commit below also blocks a repeat approval
        self._review(recommendation, approver, "APPROVED")
        procurement = ProcurementService(self.db)
        for item in items:
            procurement.create_requisition(
                PurchaseRequisitionCreate(
                    material_id=item["material_id"],
                    quantity=item["quantity"],
                    reason=f"AI recommendation #{recommendation.id} approved by {approver.full_name}",
                ),
                requested_by=approver.id,
            )
        recommendation.executed = True
        self.db.commit()
        self.db.refresh(recommendation)
        return recommendation

    def reject_recommendation(self, recommendation_id: int, approver, comments: str = None):
        recommendation = self._get_pending_recommendation(recommendation_id, approver)
        self._review(recommendation, approver, "REJECTED")
        self.db.commit()
        self.db.refresh(recommendation)
        return recommendation

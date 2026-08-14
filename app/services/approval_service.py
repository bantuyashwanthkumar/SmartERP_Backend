from fastapi import HTTPException, status
from app.models.purchase_requisition import PurchaseRequisition
from app.core.exceptions import BusinessRuleError


class ApprovalService:
    def approve_requisition(self, requisition: PurchaseRequisition, approver, comments: str = None):
        if requisition.status != "PENDING_APPROVAL":
            raise BusinessRuleError("Only pending requisitions can be approved.")
        if approver.role != "PURCHASE_MANAGER":
            raise BusinessRuleError("Only purchase managers can approve requisitions.")
        requisition.status = "APPROVED"
        requisition.approved_by = approver.id
        requisition.approver_comments = comments
        return requisition

    def reject_requisition(self, requisition: PurchaseRequisition, approver, comments: str = None):
        if requisition.status != "PENDING_APPROVAL":
            raise BusinessRuleError("Only pending requisitions can be rejected.")
        if approver.role != "PURCHASE_MANAGER":
            raise BusinessRuleError("Only purchase managers can reject requisitions.")
        requisition.status = "REJECTED"
        requisition.approved_by = approver.id
        requisition.approver_comments = comments
        return requisition
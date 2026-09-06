from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.procurement_service import ProcurementService
from app.schemas.purchase_requisition import PurchaseRequisitionCreate, PurchaseRequisitionResponse, RequisitionAction
from app.core.dependencies import get_current_user, require_role

router = APIRouter()


@router.post("/", response_model=PurchaseRequisitionResponse, status_code=status.HTTP_201_CREATED)
def create_requisition(
    requisition_data: PurchaseRequisitionCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "PRODUCTION_PLANNER", "PURCHASE_MANAGER", "BUYER"])),
):
    service = ProcurementService(db)
    return service.create_requisition(requisition_data, requested_by=current_user.id)


@router.get("/", response_model=list[PurchaseRequisitionResponse])
def list_requisitions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = ProcurementService(db)
    return service.get_requisitions(skip=skip, limit=limit)


@router.get("/{requisition_id}", response_model=PurchaseRequisitionResponse)
def get_requisition(
    requisition_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = ProcurementService(db)
    return service.get_requisition(requisition_id)


@router.patch("/{requisition_id}/approve", response_model=PurchaseRequisitionResponse)
def approve_requisition(
    requisition_id: int,
    action: RequisitionAction = None,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "PURCHASE_MANAGER"])),
):
    service = ProcurementService(db)
    return service.approve_requisition(requisition_id, current_user, action or RequisitionAction())


@router.patch("/{requisition_id}/reject", response_model=PurchaseRequisitionResponse)
def reject_requisition(
    requisition_id: int,
    action: RequisitionAction = None,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "PURCHASE_MANAGER"])),
):
    service = ProcurementService(db)
    return service.reject_requisition(requisition_id, current_user, action or RequisitionAction())
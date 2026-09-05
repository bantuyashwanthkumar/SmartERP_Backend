from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.procurement_service import ProcurementService
from app.schemas.purchase_order import PurchaseOrderCreate, PurchaseOrderResponse, PurchaseOrderUpdate, OrderAction
from app.core.dependencies import get_current_user, require_role

router = APIRouter()


@router.post("/", response_model=PurchaseOrderResponse, status_code=status.HTTP_201_CREATED)
def create_purchase_order(
    po_data: PurchaseOrderCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "BUYER", "PURCHASE_MANAGER"])),
):
    service = ProcurementService(db)
    return service.create_purchase_order(po_data, created_by=current_user.id)


@router.get("/", response_model=list[PurchaseOrderResponse])
def list_purchase_orders(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = ProcurementService(db)
    return service.get_purchase_orders(skip=skip, limit=limit)


@router.get("/{po_id}", response_model=PurchaseOrderResponse)
def get_purchase_order(
    po_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = ProcurementService(db)
    return service.get_purchase_order(po_id)


@router.put("/{po_id}", response_model=PurchaseOrderResponse)
def update_purchase_order(
    po_id: int,
    po_data: PurchaseOrderUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "BUYER"])),
):
    service = ProcurementService(db)
    po = service.get_purchase_order(po_id)
    for key, value in po_data.model_dump(exclude_unset=True).items():
        setattr(po, key, value)
    db.commit()
    db.refresh(po)
    return po


@router.patch("/{po_id}/send", response_model=PurchaseOrderResponse)
def send_purchase_order(
    po_id: int,
    action: OrderAction = None,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "BUYER"])),
):
    service = ProcurementService(db)
    return service.send_purchase_order(po_id, notes=(action.notes if action else None))


@router.patch("/{po_id}/receive", response_model=PurchaseOrderResponse)
def receive_purchase_order(
    po_id: int,
    action: OrderAction = None,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "WAREHOUSE_USER", "BUYER"])),
):
    service = ProcurementService(db)
    return service.receive_purchase_order(po_id, notes=(action.notes if action else None))
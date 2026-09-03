from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.production_service import ProductionService
from app.schemas.production_order import ProductionOrderCreate, ProductionOrderResponse, ProductionOrderUpdate, ProductionAction
from app.core.dependencies import get_current_user, require_role

router = APIRouter()


@router.post("/", response_model=ProductionOrderResponse, status_code=status.HTTP_201_CREATED)
def create_production_order(
    order_data: ProductionOrderCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "PRODUCTION_PLANNER"])),
):
    service = ProductionService(db)
    return service.create_production_order(order_data, created_by=current_user.id)


@router.get("/", response_model=list[ProductionOrderResponse])
def list_production_orders(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = ProductionService(db)
    return service.get_production_orders(skip=skip, limit=limit)


@router.get("/{order_id}", response_model=ProductionOrderResponse)
def get_production_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = ProductionService(db)
    return service.get_production_order(order_id)


@router.put("/{order_id}", response_model=ProductionOrderResponse)
def update_production_order(
    order_id: int,
    order_data: ProductionOrderUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "PRODUCTION_PLANNER"])),
):
    service = ProductionService(db)
    order = service.get_production_order(order_id)
    for key, value in order_data.model_dump(exclude_unset=True).items():
        setattr(order, key, value)
    db.commit()
    db.refresh(order)
    return order


@router.patch("/{order_id}/release", response_model=ProductionOrderResponse)
def release_production_order(
    order_id: int,
    action: ProductionAction = None,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "PRODUCTION_PLANNER"])),
):
    service = ProductionService(db)
    return service.release_production_order(order_id, notes=(action.notes if action else None))


@router.patch("/{order_id}/issue-materials", response_model=ProductionOrderResponse)
def issue_materials(
    order_id: int,
    action: ProductionAction = None,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "PRODUCTION_PLANNER", "WAREHOUSE_USER"])),
):
    service = ProductionService(db)
    return service.issue_materials(order_id, notes=(action.notes if action else None))


@router.patch("/{order_id}/complete", response_model=ProductionOrderResponse)
def complete_production_order(
    order_id: int,
    action: ProductionAction = None,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "PRODUCTION_PLANNER", "QUALITY_USER"])),
):
    service = ProductionService(db)
    return service.complete_production_order(order_id, notes=(action.notes if action else None))
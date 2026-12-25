from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.inventory_service import InventoryService
from app.models.inventory import Inventory
from app.models.inventory_transaction import InventoryTransaction
from app.schemas.inventory import InventoryCreate, InventoryUpdate, InventoryAdjust, InventoryResponse, InventoryTransactionResponse
from app.core.dependencies import get_current_user, require_role

router = APIRouter()


@router.get("/", response_model=list[InventoryResponse])
def list_inventory(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = InventoryService(db)
    return service.get_inventory(skip=skip, limit=limit)


@router.post("/", response_model=InventoryResponse, status_code=status.HTTP_201_CREATED)
def create_inventory_item(
    inventory_data: InventoryCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "WAREHOUSE_USER"])),
):
    service = InventoryService(db)
    return service.create_inventory_item(inventory_data)


@router.put("/{inventory_id}", response_model=InventoryResponse)
def update_inventory_item(
    inventory_id: int,
    inventory_data: InventoryUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "WAREHOUSE_USER"])),
):
    service = InventoryService(db)
    return service.update_inventory_item(inventory_id, inventory_data)


@router.post("/adjust", response_model=InventoryResponse)
def adjust_inventory(
    adjust_data: InventoryAdjust,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "WAREHOUSE_USER"])),
):
    service = InventoryService(db)
    return service.adjust_inventory(adjust_data)


@router.get("/low-stock", response_model=list[InventoryResponse])
def get_low_stock(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = InventoryService(db)
    return service.get_low_stock()


@router.get("/transactions", response_model=list[InventoryTransactionResponse])
def get_inventory_transactions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    return db.query(InventoryTransaction).order_by(InventoryTransaction.id.desc()).offset(skip).limit(limit).all()


# Declared last so it does not capture /low-stock and /transactions
@router.get("/{inventory_id}", response_model=InventoryResponse)
def get_inventory_item(
    inventory_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = InventoryService(db)
    return service.get_inventory_item(inventory_id)

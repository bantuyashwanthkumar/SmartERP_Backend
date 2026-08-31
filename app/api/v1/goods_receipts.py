from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.warehouse_service import WarehouseService
from app.schemas.goods_receipt import GoodsReceiptCreate, GoodsReceiptResponse
from app.core.dependencies import get_current_user, require_role

router = APIRouter()


@router.post("/", response_model=GoodsReceiptResponse, status_code=status.HTTP_201_CREATED)
def create_goods_receipt(
    receipt_data: GoodsReceiptCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "WAREHOUSE_USER"])),
):
    service = WarehouseService(db)
    return service.create_goods_receipt(receipt_data, received_by=current_user.id)


@router.get("/", response_model=list[GoodsReceiptResponse])
def list_goods_receipts(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    from app.models.goods_receipt import GoodsReceipt
    return db.query(GoodsReceipt).offset(skip).limit(limit).all()


@router.get("/{receipt_id}", response_model=GoodsReceiptResponse)
def get_goods_receipt(
    receipt_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    from app.models.goods_receipt import GoodsReceipt
    receipt = db.query(GoodsReceipt).filter(GoodsReceipt.id == receipt_id).first()
    if not receipt:
        raise HTTPException(status_code=404, detail="Goods receipt not found")
    return receipt


@router.post("/{receipt_id}/receive", response_model=GoodsReceiptResponse)
def receive_goods(
    receipt_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "WAREHOUSE_USER"])),
):
    service = WarehouseService(db)
    return service.receive_goods(receipt_id)
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.work_order import WorkOrder
from pydantic import BaseModel
from typing import Optional
from app.core.dependencies import get_current_user, require_role

router = APIRouter()


class WorkOrderCreate(BaseModel):
    production_order_id: int
    work_center: Optional[str] = None
    planned_start: Optional[str] = None
    planned_end: Optional[str] = None
    notes: Optional[str] = None


class WorkOrderResponse(BaseModel):
    id: int
    work_order_number: str
    production_order_id: int
    status: str
    work_center: Optional[str] = None

    class Config:
        from_attributes = True


@router.post("/", response_model=WorkOrderResponse, status_code=status.HTTP_201_CREATED)
def create_work_order(
    wo_data: WorkOrderCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "PRODUCTION_PLANNER"])),
):
    import uuid
    wo = WorkOrder(
        work_order_number=f"WO-{uuid.uuid4().hex[:8].upper()}",
        production_order_id=wo_data.production_order_id,
        work_center=wo_data.work_center,
        status="CREATED",
        notes=wo_data.notes,
    )
    db.add(wo)
    db.commit()
    db.refresh(wo)
    return wo


@router.get("/", response_model=list[WorkOrderResponse])
def list_work_orders(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    return db.query(WorkOrder).offset(skip).limit(limit).all()
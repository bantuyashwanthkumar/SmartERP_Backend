from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.quality_check import QualityCheck
from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.services.production_service import ProductionService
from app.core.dependencies import get_current_user, require_role

router = APIRouter()


class QualityCheckCreate(BaseModel):
    work_order_id: int
    check_type: str = "FINAL"
    notes: Optional[str] = None


class QualityCheckResponse(BaseModel):
    id: int
    work_order_id: int
    check_type: str
    status: str
    checked_by: Optional[int] = None
    checked_by_name: Optional[str] = None
    checked_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True


@router.post("/", response_model=QualityCheckResponse, status_code=status.HTTP_201_CREATED)
def create_quality_check(
    qc_data: QualityCheckCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "QUALITY_USER"])),
):
    qc = QualityCheck(
        work_order_id=qc_data.work_order_id,
        check_type=qc_data.check_type,
        status="PENDING",
        notes=qc_data.notes,
    )
    db.add(qc)
    db.commit()
    db.refresh(qc)
    return qc


@router.get("/", response_model=list[QualityCheckResponse])
def list_quality_checks(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    return db.query(QualityCheck).offset(skip).limit(limit).all()


@router.post("/{check_id}/pass", response_model=QualityCheckResponse)
def pass_quality_check(
    check_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "QUALITY_USER"])),
):
    return ProductionService(db).pass_quality_check(check_id, checked_by=current_user.id)

from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.audit_log import AuditLog
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/audit-logs", tags=["Audit Logs"])


class AuditLogResponse(BaseModel):
    id: int
    user_id: int = None
    action: str
    table_name: str = None
    record_id: int = None
    old_values: str = None
    new_values: str = None
    ip_address: str = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


@router.get("/", response_model=list[AuditLogResponse])
def list_audit_logs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN"])),
):
    return db.query(AuditLog).offset(skip).limit(limit).all()


@router.get("/{audit_id}", response_model=AuditLogResponse)
def get_audit_log(
    audit_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN"])),
):
    audit = db.query(AuditLog).filter(AuditLog.id == audit_id).first()
    if not audit:
        raise HTTPException(status_code=404, detail="Audit log not found")
    return audit
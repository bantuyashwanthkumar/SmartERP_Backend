from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.bill_of_material import BillOfMaterial
from app.models.product import Product
from app.models.raw_material import RawMaterial
from pydantic import BaseModel
from typing import Optional
from app.core.dependencies import get_current_user, require_role

router = APIRouter()


class BOMCreate(BaseModel):
    product_id: int
    raw_material_id: int
    quantity_required: float
    unit_of_measure: str = "units"
    notes: Optional[str] = None


class BOMResponse(BaseModel):
    id: int
    product_id: int
    raw_material_id: int
    quantity_required: float
    unit_of_measure: str
    notes: Optional[str] = None

    class Config:
        from_attributes = True


@router.post("/", response_model=BOMResponse, status_code=status.HTTP_201_CREATED)
def create_bom(
    bom_data: BOMCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "PRODUCTION_PLANNER"])),
):
    bom = BillOfMaterial(**bom_data.model_dump())
    db.add(bom)
    db.commit()
    db.refresh(bom)
    return bom


@router.get("/", response_model=list[BOMResponse])
def list_boms(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    return db.query(BillOfMaterial).offset(skip).limit(limit).all()


@router.get("/product/{product_id}", response_model=list[BOMResponse])
def get_boms_by_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    return db.query(BillOfMaterial).filter(BillOfMaterial.product_id == product_id).all()
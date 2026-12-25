from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.raw_material import RawMaterial
from app.schemas.product import RawMaterialCreate, RawMaterialResponse, RawMaterialUpdate
from app.core.dependencies import get_current_user, require_role

router = APIRouter()


@router.post("/", response_model=RawMaterialResponse, status_code=status.HTTP_201_CREATED)
def create_raw_material(
    rm_data: RawMaterialCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "PURCHASE_MANAGER", "BUYER"])),
):
    rm = RawMaterial(**rm_data.model_dump())
    db.add(rm)
    db.commit()
    db.refresh(rm)
    return rm


@router.get("/", response_model=list[RawMaterialResponse])
def list_raw_materials(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    return db.query(RawMaterial).offset(skip).limit(limit).all()


@router.get("/{rm_id}", response_model=RawMaterialResponse)
def get_raw_material(
    rm_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    rm = db.query(RawMaterial).filter(RawMaterial.id == rm_id).first()
    if not rm:
        raise HTTPException(status_code=404, detail="Raw material not found")
    return rm


@router.put("/{rm_id}", response_model=RawMaterialResponse)
def update_raw_material(
    rm_id: int,
    rm_data: RawMaterialUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "PURCHASE_MANAGER", "BUYER"])),
):
    rm = db.query(RawMaterial).filter(RawMaterial.id == rm_id).first()
    if not rm:
        raise HTTPException(status_code=404, detail="Raw material not found")
    for key, value in rm_data.model_dump(exclude_unset=True).items():
        setattr(rm, key, value)
    db.commit()
    db.refresh(rm)
    return rm


@router.delete("/{rm_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_raw_material(
    rm_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "PURCHASE_MANAGER", "BUYER"])),
):
    rm = db.query(RawMaterial).filter(RawMaterial.id == rm_id).first()
    if not rm:
        raise HTTPException(status_code=404, detail="Raw material not found")
    db.delete(rm)
    db.commit()
    return None
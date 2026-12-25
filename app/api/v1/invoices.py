from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.finance_service import FinanceService
from app.schemas.invoice import InvoiceCreate, InvoiceResponse, PaymentCreate, PaymentResponse
from app.core.dependencies import get_current_user, require_role

router = APIRouter()


@router.post("/", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
def create_invoice(
    invoice_data: InvoiceCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "FINANCE_USER", "SALES_USER"])),
):
    service = FinanceService(db)
    return service.create_invoice(invoice_data)


@router.get("/", response_model=list[InvoiceResponse])
def list_invoices(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = FinanceService(db)
    return service.get_invoices(skip=skip, limit=limit)


# Declared before /{invoice_id} so "payments" is not parsed as an id
@router.get("/payments", response_model=list[PaymentResponse])
def list_payments(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    return FinanceService(db).get_payments(skip=skip, limit=limit)


@router.get("/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = FinanceService(db)
    return service.get_invoice(invoice_id)


@router.post("/{invoice_id}/payment", response_model=PaymentResponse)
def add_payment(
    invoice_id: int,
    payment_data: PaymentCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "FINANCE_USER"])),
):
    payment_data.invoice_id = invoice_id
    service = FinanceService(db)
    return service.add_payment(payment_data)
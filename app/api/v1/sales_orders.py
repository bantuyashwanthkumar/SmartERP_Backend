from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.sales_service import SalesService
from app.models.invoice import Invoice
from app.schemas.sales_order import SalesOrderCreate, SalesOrderResponse, SalesOrderUpdate
from app.core.dependencies import get_current_user, require_role
import uuid

router = APIRouter()


@router.post("/", response_model=SalesOrderResponse, status_code=status.HTTP_201_CREATED)
def create_sales_order(
    order_data: SalesOrderCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "SALES_USER"])),
):
    service = SalesService(db)
    return service.create_sales_order(order_data, created_by=current_user.id)


@router.get("/", response_model=list[SalesOrderResponse])
def list_sales_orders(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = SalesService(db)
    return service.get_sales_orders(skip=skip, limit=limit)


@router.get("/{order_id}", response_model=SalesOrderResponse)
def get_sales_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = SalesService(db)
    return service.get_sales_order(order_id)


@router.put("/{order_id}", response_model=SalesOrderResponse)
def update_sales_order(
    order_id: int,
    order_data: SalesOrderUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "SALES_USER"])),
):
    service = SalesService(db)
    order = service.get_sales_order(order_id)
    for key, value in order_data.model_dump(exclude_unset=True).items():
        setattr(order, key, value)
    db.commit()
    db.refresh(order)
    return order


@router.post("/{order_id}/allocate", response_model=SalesOrderResponse)
def allocate_inventory(
    order_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "SALES_USER", "WAREHOUSE_USER"])),
):
    service = SalesService(db)
    return service.allocate_inventory(order_id)


@router.post("/{order_id}/ship", response_model=SalesOrderResponse)
def ship_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "WAREHOUSE_USER", "SALES_USER"])),
):
    service = SalesService(db)
    return service.ship_order(order_id)


@router.post("/{order_id}/invoice", response_model=dict)
def generate_invoice(
    order_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["ADMIN", "SALES_USER", "FINANCE_USER"])),
):
    order = SalesService(db).get_sales_order(order_id)
    if order.status != "SHIPPED":
        raise HTTPException(status_code=400, detail="Only shipped orders can be invoiced")

    existing_invoice = db.query(Invoice).filter(
        Invoice.sales_order_id == order_id
    ).first()
    if existing_invoice:
        raise HTTPException(status_code=400, detail="Invoice already exists for this order")

    invoice_number = f"INV-{uuid.uuid4().hex[:8].upper()}"
    invoice = Invoice(
        invoice_number=invoice_number,
        sales_order_id=order.id,
        customer_name=order.customer_name,
        invoice_type="SALES",
        total_amount=order.total_amount,
        status="DRAFT",
        notes=f"Invoice for {order.order_number}",
    )
    db.add(invoice)
    order.status = "INVOICED"
    db.commit()
    db.refresh(invoice)

    return {"invoice_id": invoice.id, "invoice_number": invoice_number, "total_amount": invoice.total_amount}
from fastapi import HTTPException, status
from app.models.invoice import Invoice
from app.models.payment import Payment
from app.models.sales_order import SalesOrder
from app.schemas.invoice import InvoiceCreate, InvoiceUpdate, PaymentCreate
import uuid


class FinanceService:
    def __init__(self, db):
        self.db = db

    def create_invoice(self, invoice_data: InvoiceCreate):
        invoice_number = f"INV-{uuid.uuid4().hex[:8].upper()}"
        invoice = Invoice(
            invoice_number=invoice_number,
            sales_order_id=invoice_data.sales_order_id,
            customer_name=invoice_data.customer_name,
            invoice_type=invoice_data.invoice_type,
            total_amount=invoice_data.total_amount,
            status=invoice_data.status,
            due_date=invoice_data.due_date,
            notes=invoice_data.notes,
        )
        self.db.add(invoice)
        self.db.commit()
        self.db.refresh(invoice)
        return invoice

    def get_invoices(self, skip: int = 0, limit: int = 100):
        return self.db.query(Invoice).offset(skip).limit(limit).all()

    def get_invoice(self, invoice_id: int):
        invoice = self.db.query(Invoice).filter(Invoice.id == invoice_id).first()
        if not invoice:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Invoice not found",
            )
        return invoice

    def add_payment(self, payment_data: PaymentCreate):
        invoice = self.get_invoice(payment_data.invoice_id)
        payment = Payment(
            invoice_id=payment_data.invoice_id,
            amount=payment_data.amount,
            payment_method=payment_data.payment_method,
            reference_number=payment_data.reference_number,
            notes=payment_data.notes,
        )
        self.db.add(payment)

        # Update invoice status
        total_paid = sum(p.amount for p in invoice.payments) + payment_data.amount
        if total_paid >= invoice.total_amount:
            invoice.status = "PAID"
        else:
            invoice.status = "PARTIAL"

        self.db.commit()
        self.db.refresh(payment)
        return payment
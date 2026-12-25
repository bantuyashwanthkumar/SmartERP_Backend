from fastapi import HTTPException, status
from app.core.exceptions import BusinessRuleError, NotFoundError
from app.models.goods_receipt import GoodsReceipt
from app.models.goods_receipt_line import GoodsReceiptLine
from app.models.inventory import Inventory
from app.models.inventory_transaction import InventoryTransaction
from app.models.invoice import Invoice
from app.models.purchase_order import PurchaseOrder
from app.models.warehouse import Warehouse
from app.services.inventory_service import InventoryService
from app.schemas.goods_receipt import GoodsReceiptCreate
import uuid
from datetime import datetime, timezone


class WarehouseService:
    def __init__(self, db):
        self.inventory_service = InventoryService(db)
        self.db = db

    def _get_receivable_order(self, purchase_order_id: int) -> PurchaseOrder:
        po = self.db.get(PurchaseOrder, purchase_order_id)
        if not po:
            raise NotFoundError("Purchase order not found")
        if po.status not in ["SENT", "CONFIRMED", "SHIPPED"]:
            raise BusinessRuleError("Only sent/confirmed/shipped purchase orders can be received.")
        return po

    def create_goods_receipt(self, receipt_data: GoodsReceiptCreate, received_by: int = None):
        po = self._get_receivable_order(receipt_data.purchase_order_id)
        if not self.db.get(Warehouse, receipt_data.warehouse_id):
            raise NotFoundError("Warehouse not found")

        receipt = GoodsReceipt(
            receipt_number=f"GR-{uuid.uuid4().hex[:8].upper()}",
            purchase_order_id=po.id,
            warehouse_id=receipt_data.warehouse_id,
            status="PENDING",
            notes=receipt_data.notes,
            received_by=received_by,
        )
        for line in receipt_data.lines:
            receipt.lines.append(GoodsReceiptLine(
                material_id=line.material_id,
                material_name=line.material_name,
                quantity_received=line.quantity_received,
                quantity_accepted=line.quantity_accepted,
                quantity_rejected=line.quantity_rejected,
            ))
        if not receipt_data.lines:
            # No explicit lines: receive everything still outstanding on the order
            for po_line in po.lines:
                outstanding = po_line.quantity - (po_line.received_quantity or 0)
                if outstanding > 0:
                    receipt.lines.append(GoodsReceiptLine(
                        material_id=po_line.material_id,
                        material_name=po_line.material_name,
                        quantity_received=outstanding,
                        quantity_accepted=outstanding,
                    ))

        self.db.add(receipt)
        self.db.commit()
        self.db.refresh(receipt)
        return receipt

    def receive_goods(self, receipt_id: int):
        receipt = self.db.get(GoodsReceipt, receipt_id)
        if not receipt:
            raise NotFoundError("Goods receipt not found")
        if receipt.status == "RECEIVED":
            raise BusinessRuleError("Goods receipt has already been received.")
        po = self._get_receivable_order(receipt.purchase_order_id)

        invoice_total = 0.0
        for line in receipt.lines:
            if line.material_id is None:
                raise BusinessRuleError("Goods receipt line has no raw material assigned.")
            quantity = line.quantity_accepted or line.quantity_received
            inv_item = self.db.query(Inventory).filter(
                Inventory.raw_material_id == line.material_id,
                Inventory.warehouse_id == receipt.warehouse_id,
            ).first()
            if not inv_item:
                inv_item = Inventory(
                    raw_material_id=line.material_id,
                    warehouse_id=receipt.warehouse_id,
                    location="A-01",
                    quantity_on_hand=0.0,
                    quantity_reserved=0.0,
                )
                self.db.add(inv_item)
            inv_item.quantity_on_hand += quantity
            inv_item.last_movement_date = datetime.now(timezone.utc)
            self.db.flush()
            self.db.add(InventoryTransaction(
                inventory_id=inv_item.id,
                transaction_type="IN",
                quantity=quantity,
                reference_type="goods_receipt",
                reference_id=receipt.id,
                notes=f"Received {receipt.receipt_number} for {po.order_number}",
            ))

            po_line = next((pl for pl in po.lines if pl.material_id == line.material_id), None)
            if po_line:
                po_line.received_quantity = (po_line.received_quantity or 0) + quantity
                invoice_total += quantity * po_line.unit_price

        receipt.status = "RECEIVED"
        receipt.received_at = datetime.now(timezone.utc)
        if all((pl.received_quantity or 0) >= pl.quantity for pl in po.lines):
            po.status = "RECEIVED"

        if invoice_total > 0:
            self.db.add(Invoice(
                invoice_number=f"SINV-{uuid.uuid4().hex[:8].upper()}",
                customer_name=po.supplier_name or "Unknown supplier",
                invoice_type="PURCHASE",
                total_amount=invoice_total,
                status="DRAFT",
                notes=receipt.receipt_number,
            ))

        self.db.commit()
        self.db.refresh(receipt)
        return receipt

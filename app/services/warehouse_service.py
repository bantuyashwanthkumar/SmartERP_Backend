from fastapi import HTTPException, status
from app.models.goods_receipt import GoodsReceipt
from app.models.goods_receipt_line import GoodsReceiptLine
from app.services.inventory_service import InventoryService
from app.schemas.goods_receipt import GoodsReceiptCreate
import uuid


class WarehouseService:
    def __init__(self, db):
        self.inventory_service = InventoryService(db)
        self.db = db

    def create_goods_receipt(self, receipt_data: GoodsReceiptCreate, received_by: int = None):
        receipt_number = f"GR-{uuid.uuid4().hex[:8].upper()}"
        receipt = GoodsReceipt(
            receipt_number=receipt_number,
            purchase_order_id=receipt_data.purchase_order_id,
            warehouse_id=receipt_data.warehouse_id,
            status="PENDING",
            received_by=received_by,
        )
        self.db.add(receipt)
        self.db.commit()
        self.db.refresh(receipt)

        for line in receipt_data.lines:
            line_obj = GoodsReceiptLine(
                receipt_id=receipt.id,
                material_name=line.material_name,
                quantity_received=line.quantity_received,
                quantity_accepted=line.quantity_accepted,
                quantity_rejected=line.quantity_rejected,
            )
            self.db.add(line_obj)

        self.db.commit()
        self.db.refresh(receipt)
        return receipt

    def receive_goods(self, receipt_id: int):
        receipt = self.db.query(GoodsReceipt).filter(GoodsReceipt.id == receipt_id).first()
        if not receipt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Goods receipt not found",
            )
        receipt.status = "RECEIVED"
        self.db.commit()
        self.db.refresh(receipt)

        # Update inventory
        for line in receipt.lines:
            inv_item = self.db.query(Inventory).filter(
                Inventory.raw_material_id == line.material_id,
                Inventory.warehouse_id == receipt.warehouse_id,
            ).first()
            if inv_item:
                inv_item.quantity_on_hand += line.quantity_accepted or line.quantity_received
            else:
                inv_item = Inventory(
                    raw_material_id=line.material_id,
                    warehouse_id=receipt.warehouse_id,
                    location="A-01",
                    quantity_on_hand=line.quantity_accepted or line.quantity_received,
                )
                self.db.add(inv_item)

        self.db.commit()
        return receipt
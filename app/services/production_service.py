from fastapi import HTTPException, status
from app.models.production_order import ProductionOrder
from app.models.production_order_material import ProductionOrderMaterial
from app.models.work_order import WorkOrder
from app.models.raw_material import RawMaterial
from app.models.product import Product
from app.models.inventory import Inventory
from app.models.inventory_transaction import InventoryTransaction
from app.services.inventory_service import InventoryService
from app.repositories.production_repository import ProductionRepository
from app.core.exceptions import BusinessRuleError
from app.schemas.production_order import ProductionOrderCreate, ProductionOrderUpdate, ProductionAction
import uuid
from datetime import datetime


class ProductionService:
    def __init__(self, db):
        self.production_repository = ProductionRepository(db)
        self.inventory_service = InventoryService(db)
        self.db = db

    def create_production_order(self, order_data: ProductionOrderCreate, created_by: int = None):
        order_number = f"WO-{uuid.uuid4().hex[:8].upper()}"
        order = ProductionOrder(
            order_number=order_number,
            product_id=order_data.product_id,
            product_name=order_data.product_name,
            quantity_planned=order_data.quantity_planned,
            status=order_data.status,
            notes=order_data.notes,
            created_by=created_by,
        )
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)

        for material in order_data.materials:
            mat_obj = ProductionOrderMaterial(
                production_order_id=order.id,
                raw_material_id=material.raw_material_id,
                raw_material_name=material.raw_material_name,
                quantity_required=material.quantity_required,
            )
            self.db.add(mat_obj)

        self.db.commit()
        self.db.refresh(order)
        return order

    def get_production_orders(self, skip: int = 0, limit: int = 100):
        return self.production_repository.get_all(skip=skip, limit=limit)

    def get_production_order(self, order_id: int):
        order = self.production_repository.get(order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Production order not found",
            )
        return order

    def release_production_order(self, order_id: int, notes: str = None):
        order = self.get_production_order(order_id)
        if order.status != "PLANNED":
            raise BusinessRuleError("Only planned production orders can be released.")
        order.status = "RELEASED"
        if notes:
            order.notes = notes
        self.db.commit()
        self.db.refresh(order)
        return order

    def issue_materials(self, order_id: int, notes: str = None):
        order = self.get_production_order(order_id)
        if order.status != "RELEASED":
            raise BusinessRuleError("Only released production orders can have materials issued.")

        for mat in order.materials:
            raw_material = self.db.query(RawMaterial).filter(RawMaterial.id == mat.raw_material_id).first()
            if not raw_material:
                continue
            inventory_item = self.db.query(Inventory).filter(
                Inventory.raw_material_id == mat.raw_material_id
            ).first()
            if inventory_item:
                if inventory_item.quantity_available < mat.quantity_required:
                    raise BusinessRuleError(
                        f"Insufficient stock for {raw_material.name}"
                    )
                inventory_item.quantity_on_hand -= mat.quantity_required
                mat.quantity_issued = mat.quantity_required

                transaction = InventoryTransaction(
                    inventory_id=inventory_item.id,
                    transaction_type="OUT",
                    quantity=mat.quantity_required,
                    reference_type="production_order",
                    reference_id=order.id,
                    notes=notes or f"Materials issued for {order.order_number}",
                )
                self.db.add(transaction)

        order.status = "IN_PROGRESS"
        self.db.commit()
        self.db.refresh(order)
        return order

    def complete_production_order(self, order_id: int, notes: str = None):
        order = self.get_production_order(order_id)
        if order.status != "IN_PROGRESS":
            raise BusinessRuleError("Only in-progress production orders can be completed.")

        order.status = "COMPLETED"
        order.quantity_produced = order.quantity_planned
        order.completion_date = datetime.utcnow()
        if notes:
            order.notes = notes

        # Add finished goods to inventory
        product = self.db.query(Product).filter(Product.id == order.product_id).first()
        if product:
            inv_item = self.db.query(Inventory).filter(
                Inventory.product_id == order.product_id,
                Inventory.warehouse_id == 1,  # Default warehouse
            ).first()
            if inv_item:
                inv_item.quantity_on_hand += order.quantity_planned
            else:
                inv_item = Inventory(
                    product_id=order.product_id,
                    warehouse_id=1,
                    location="A-01",
                    quantity_on_hand=order.quantity_planned,
                )
                self.db.add(inv_item)

            transaction = InventoryTransaction(
                inventory_id=inv_item.id,
                transaction_type="IN",
                quantity=order.quantity_planned,
                reference_type="production_order",
                reference_id=order.id,
                notes=notes or f"Finished goods added for {order.order_number}",
            )
            self.db.add(transaction)

        self.db.commit()
        self.db.refresh(order)
        return order
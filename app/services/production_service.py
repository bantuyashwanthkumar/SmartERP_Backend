from fastapi import HTTPException, status
from app.models.production_order import ProductionOrder
from app.models.production_order_material import ProductionOrderMaterial
from app.models.work_order import WorkOrder
from app.models.bill_of_material import BillOfMaterial
from app.models.quality_check import QualityCheck
from app.models.warehouse import Warehouse
from app.models.raw_material import RawMaterial
from app.models.product import Product
from app.models.inventory import Inventory
from app.models.inventory_transaction import InventoryTransaction
from app.services.inventory_service import InventoryService
from app.repositories.production_repository import ProductionRepository
from app.core.exceptions import BusinessRuleError, NotFoundError
from app.schemas.production_order import ProductionOrderCreate, ProductionOrderUpdate, ProductionAction
import uuid
from datetime import datetime, timezone


class ProductionService:
    def __init__(self, db):
        self.production_repository = ProductionRepository(db)
        self.inventory_service = InventoryService(db)
        self.db = db

    def create_production_order(self, order_data: ProductionOrderCreate, created_by: int = None):
        product = self.db.get(Product, order_data.product_id)
        if not product:
            raise NotFoundError("Product not found")

        order = ProductionOrder(
            order_number=f"MO-{uuid.uuid4().hex[:8].upper()}",
            sales_order_number=order_data.sales_order_number,
            product_id=product.id,
            product_name=order_data.product_name or product.name,
            quantity_planned=order_data.quantity_planned,
            status=order_data.status,
            notes=order_data.notes,
            created_by=created_by,
        )
        for material in order_data.materials:
            order.materials.append(ProductionOrderMaterial(
                raw_material_id=material.raw_material_id,
                raw_material_name=material.raw_material_name,
                quantity_required=material.quantity_required,
            ))
        if not order_data.materials:
            bom_lines = self.db.query(BillOfMaterial).filter(
                BillOfMaterial.product_id == product.id
            ).all()
            if not bom_lines:
                raise BusinessRuleError(f"{product.name} has no bill of materials.")
            for bom in bom_lines:
                order.materials.append(ProductionOrderMaterial(
                    raw_material_id=bom.raw_material_id,
                    raw_material_name=bom.raw_material.name,
                    quantity_required=bom.quantity_required * order_data.quantity_planned,
                ))

        self.db.add(order)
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
        order.start_date = datetime.now(timezone.utc)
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
            stock = self.db.query(Inventory).filter(
                Inventory.raw_material_id == mat.raw_material_id
            ).order_by(Inventory.id).all()
            if sum(item.quantity_available for item in stock) < mat.quantity_required:
                raise BusinessRuleError(f"Insufficient stock for {mat.raw_material.name}")

            remaining = mat.quantity_required
            for item in stock:
                taken = min(remaining, max(item.quantity_available, 0))
                if taken <= 0:
                    continue
                item.quantity_on_hand -= taken
                item.last_movement_date = datetime.now(timezone.utc)
                remaining -= taken
                self.db.add(InventoryTransaction(
                    inventory_id=item.id,
                    transaction_type="OUT",
                    quantity=taken,
                    reference_type="production_order",
                    reference_id=order.id,
                    notes=notes or f"Materials issued for {order.order_number}",
                ))
            mat.quantity_issued = mat.quantity_required

        # Track the batch on the shop floor and queue its final inspection
        work_order = WorkOrder(
            work_order_number=f"WO-{uuid.uuid4().hex[:8].upper()}",
            production_order_id=order.id,
            status="IN_PROGRESS",
            actual_start=datetime.now(timezone.utc),
        )
        work_order.quality_checks.append(QualityCheck(check_type="FINAL", status="PENDING"))
        self.db.add(work_order)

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
        order.completion_date = datetime.now(timezone.utc)
        if notes:
            order.notes = notes

        # Add finished goods to inventory
        product = self.db.query(Product).filter(Product.id == order.product_id).first()
        if product:
            inv_item = self.db.query(Inventory).filter(
                Inventory.product_id == order.product_id
            ).order_by(Inventory.id).first()
            if not inv_item:
                warehouse = self.db.query(Warehouse).order_by(Warehouse.id).first()
                if not warehouse:
                    raise BusinessRuleError("Create a warehouse before completing production.")
                inv_item = Inventory(
                    product_id=order.product_id,
                    warehouse_id=warehouse.id,
                    location="A-01",
                    quantity_on_hand=0.0,
                    quantity_reserved=0.0,
                )
                self.db.add(inv_item)
            inv_item.quantity_on_hand += order.quantity_planned
            inv_item.last_movement_date = datetime.now(timezone.utc)
            self.db.flush()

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

    def pass_quality_check(self, check_id: int, checked_by: int):
        check = self.db.get(QualityCheck, check_id)
        if not check:
            raise NotFoundError("Quality check not found")
        if check.status != "PENDING":
            raise BusinessRuleError("Only pending quality checks can be passed.")

        now = datetime.now(timezone.utc)
        check.status = "PASSED"
        check.checked_by = checked_by
        check.checked_at = now
        if check.check_type == "FINAL":
            check.work_order.status = "COMPLETED"
            check.work_order.actual_end = now
            # Commits the check, work order and finished goods together
            self.complete_production_order(check.work_order.production_order_id)
        else:
            self.db.commit()
        self.db.refresh(check)
        return check

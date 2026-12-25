from fastapi import HTTPException, status
from app.models.sales_order import SalesOrder
from app.models.sales_order_line import SalesOrderLine
from app.models.product import Product
from app.models.inventory import Inventory
from app.models.inventory_transaction import InventoryTransaction
from app.repositories.sales_repository import SalesRepository
from app.core.exceptions import BusinessRuleError, NotFoundError
from app.schemas.sales_order import SalesOrderCreate, SalesOrderUpdate
import uuid


class SalesService:
    def __init__(self, db):
        self.sales_repository = SalesRepository(db)
        self.db = db

    def create_sales_order(self, order_data: SalesOrderCreate, created_by: int = None):
        order = SalesOrder(
            order_number=f"SO-{uuid.uuid4().hex[:8].upper()}",
            customer_name=order_data.customer_name,
            customer_email=order_data.customer_email,
            status=order_data.status,
            due_date=order_data.due_date,
            notes=order_data.notes,
            created_by=created_by,
        )
        for line in order_data.lines:
            product = self.db.get(Product, line.product_id)
            if not product:
                raise NotFoundError(f"Product {line.product_id} not found")
            unit_price = product.sales_price if line.unit_price is None else line.unit_price
            order.lines.append(SalesOrderLine(
                product_id=line.product_id,
                quantity=line.quantity,
                unit_price=unit_price,
                line_total=line.quantity * unit_price,
            ))

        order.total_amount = sum(line.line_total for line in order.lines)
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)
        return order

    def get_sales_orders(self, skip: int = 0, limit: int = 100):
        return self.sales_repository.get_all(skip=skip, limit=limit)

    def get_sales_order(self, order_id: int):
        order = self.sales_repository.get(order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sales order not found",
            )
        return order

    def allocate_inventory(self, order_id: int):
        order = self.get_sales_order(order_id)
        if order.status != "CREATED":
            raise BusinessRuleError("Only created orders can be allocated.")

        for line in order.lines:
            inv_item = self.db.query(Inventory).filter(
                Inventory.product_id == line.product_id,
                Inventory.quantity_on_hand - Inventory.quantity_reserved >= line.quantity,
            ).first()
            if not inv_item:
                raise BusinessRuleError(
                    f"Insufficient stock for {line.product.name}"
                )
            inv_item.quantity_reserved += line.quantity
            self.db.flush()

            transaction = InventoryTransaction(
                inventory_id=inv_item.id,
                transaction_type="RESERVED",
                quantity=line.quantity,
                reference_type="sales_order",
                reference_id=order.id,
                notes=f"Reserved for {order.order_number}",
            )
            self.db.add(transaction)

        order.status = "ALLOCATED"
        self.db.commit()
        self.db.refresh(order)
        return order

    def ship_order(self, order_id: int):
        order = self.get_sales_order(order_id)
        if order.status not in ["ALLOCATED", "CONFIRMED"]:
            raise BusinessRuleError("Only allocated orders can be shipped.")

        for line in order.lines:
            reserved = line.quantity if order.status == "ALLOCATED" else 0
            inv_item = self.db.query(Inventory).filter(
                Inventory.product_id == line.product_id,
                Inventory.quantity_on_hand >= line.quantity,
                Inventory.quantity_reserved >= reserved,
            ).first()
            if not inv_item:
                raise BusinessRuleError(f"Insufficient stock for {line.product.name}")
            inv_item.quantity_reserved -= reserved
            inv_item.quantity_on_hand -= line.quantity
            self.db.flush()
            self.db.add(InventoryTransaction(
                inventory_id=inv_item.id,
                transaction_type="OUT",
                quantity=line.quantity,
                reference_type="sales_order",
                reference_id=order.id,
                notes=f"Shipped for {order.order_number}",
            ))

        order.status = "SHIPPED"
        self.db.commit()
        self.db.refresh(order)
        return order
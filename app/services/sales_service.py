from fastapi import HTTPException, status
from app.models.sales_order import SalesOrder
from app.models.sales_order_line import SalesOrderLine
from app.models.product import Product
from app.models.inventory import Inventory
from app.models.inventory_transaction import InventoryTransaction
from app.repositories.sales_repository import SalesRepository
from app.core.exceptions import BusinessRuleError
from app.schemas.sales_order import SalesOrderCreate, SalesOrderUpdate
import uuid


class SalesService:
    def __init__(self, db):
        self.sales_repository = SalesRepository(db)
        self.db = db

    def create_sales_order(self, order_data: SalesOrderCreate, created_by: int = None):
        order_number = f"SO-{uuid.uuid4().hex[:8].upper()}"
        order = SalesOrder(
            order_number=order_number,
            customer_name=order_data.customer_name,
            customer_email=order_data.customer_email,
            status=order_data.status,
            notes=order_data.notes,
            created_by=created_by,
        )
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)

        total = 0
        for line in order_data.lines:
            product = self.db.query(Product).filter(Product.id == line.product_id).first()
            if not product:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Product {line.product_id} not found",
                )
            line_total = line.quantity * line.unit_price
            total += line_total
            line_obj = SalesOrderLine(
                sales_order_id=order.id,
                product_id=line.product_id,
                quantity=line.quantity,
                unit_price=line.unit_price,
                line_total=line_total,
            )
            self.db.add(line_obj)

        order.total_amount = total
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
                Inventory.quantity_available >= line.quantity,
            ).first()
            if not inv_item:
                raise BusinessRuleError(
                    f"Insufficient stock for product {line.product_id}"
                )
            inv_item.quantity_reserved += line.quantity

            transaction = InventoryTransaction(
                inventory_id=inv_item.id,
                transaction_type="OUT",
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
            inv_item = self.db.query(Inventory).filter(
                Inventory.product_id == line.product_id
            ).first()
            if inv_item:
                inv_item.quantity_reserved -= line.quantity
                inv_item.quantity_on_hand -= line.quantity

                transaction = InventoryTransaction(
                    inventory_id=inv_item.id,
                    transaction_type="OUT",
                    quantity=line.quantity,
                    reference_type="sales_order",
                    reference_id=order.id,
                    notes=f"Shipped for {order.order_number}",
                )
                self.db.add(transaction)

        order.status = "SHIPPED"
        self.db.commit()
        self.db.refresh(order)
        return order
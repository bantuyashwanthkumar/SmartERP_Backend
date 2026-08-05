from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.inventory import Inventory
from app.models.sales_order import SalesOrder
from app.models.purchase_order import PurchaseOrder
from app.models.purchase_requisition import PurchaseRequisition
from app.models.production_order import ProductionOrder


class DashboardRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_kpis(self):
        total_sales = self.db.query(SalesOrder).count()
        open_po = (
            self.db.query(PurchaseOrder)
            .filter(PurchaseOrder.status.in_(["DRAFT", "SENT", "CONFIRMED", "SHIPPED"]))
            .count()
        )
        pending_approvals = (
            self.db.query(PurchaseRequisition)
            .filter(PurchaseRequisition.status == "PENDING_APPROVAL")
            .count()
        )
        low_stock = (
            self.db.query(Inventory)
            .filter(Inventory.quantity_on_hand <= 10)
            .count()
        )
        delayed_production = (
            self.db.query(ProductionOrder)
            .filter(ProductionOrder.status == "DELAYED")
            .count()
        )
        delayed_sales = (
            self.db.query(SalesOrder)
            .filter(SalesOrder.status.in_(["CREATED", "CONFIRMED"]))
            .count()
        )

        return {
            "total_sales_orders": total_sales,
            "open_purchase_orders": open_po,
            "pending_approvals": pending_approvals,
            "low_stock_items": low_stock,
            "delayed_production_orders": delayed_production,
            "delayed_customer_orders": delayed_sales,
            "supplier_on_time_delivery_rate": 95.0,
            "inventory_turnover": 4.5,
            "production_completion_rate": 88.0,
        }

    def get_low_stock_items(self) -> List:
        return self.db.query(Inventory).filter(Inventory.quantity_on_hand <= 10).all()

    def get_delayed_orders(self) -> List:
        return self.db.query(ProductionOrder).filter(ProductionOrder.status == "DELAYED").all()

    def get_pending_approvals(self) -> List:
        return self.db.query(PurchaseRequisition).filter(PurchaseRequisition.status == "PENDING_APPROVAL").all()

    def get_supplier_performance(self) -> List:
        return []
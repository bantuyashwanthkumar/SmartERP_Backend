from datetime import date, datetime, timedelta, timezone
from typing import List
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from app.models.inventory import Inventory
from app.models.inventory_transaction import InventoryTransaction
from app.models.invoice import Invoice
from app.models.supplier import Supplier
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
        low_stock = len(self.get_low_stock_items())
        delayed_production = (
            self.db.query(ProductionOrder)
            .filter(ProductionOrder.status == "DELAYED")
            .count()
        )
        delayed_sales = (
            self.db.query(SalesOrder)
            .filter(
                SalesOrder.due_date < date.today(),
                SalesOrder.status.notin_(["SHIPPED", "INVOICED", "CANCELLED"]),
            )
            .count()
        )
        on_time_rate = self.db.query(func.avg(Supplier.on_time_delivery_rate)).scalar() or 0.0
        production_total = (
            self.db.query(ProductionOrder).filter(ProductionOrder.status != "CANCELLED").count()
        )
        production_done = (
            self.db.query(ProductionOrder).filter(ProductionOrder.status == "COMPLETED").count()
        )

        now = datetime.now(timezone.utc)
        valuation = sum(
            item.quantity_on_hand * self._unit_value(item) for item in self._inventory()
        )
        issued = (
            self.db.query(InventoryTransaction)
            .filter(
                InventoryTransaction.transaction_type == "OUT",
                InventoryTransaction.created_at >= now - timedelta(days=365),
            )
            .all()
        )
        issued_value = sum(tx.quantity * self._unit_value(tx.inventory) for tx in issued)
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        monthly_revenue = (
            self.db.query(func.sum(SalesOrder.total_amount))
            .filter(SalesOrder.created_at >= month_start, SalesOrder.status != "CANCELLED")
            .scalar()
            or 0.0
        )
        open_supplier_invoices = (
            self.db.query(Invoice)
            .filter(
                Invoice.invoice_type == "PURCHASE",
                Invoice.status.notin_(["PAID", "CANCELLED"]),
            )
            .all()
        )

        return {
            "total_sales_orders": total_sales,
            "open_purchase_orders": open_po,
            "pending_approvals": pending_approvals,
            "low_stock_items": low_stock,
            "delayed_production_orders": delayed_production,
            "delayed_customer_orders": delayed_sales,
            "supplier_on_time_delivery_rate": round(on_time_rate, 1),
            "inventory_turnover": round(issued_value / valuation, 1) if valuation else 0.0,
            "production_completion_rate": (
                round(production_done / production_total * 100, 1) if production_total else 0.0
            ),
            "inventory_valuation": valuation,
            "monthly_revenue": monthly_revenue,
            "pending_liabilities": sum(
                inv.total_amount - inv.paid_amount for inv in open_supplier_invoices
            ),
        }

    def get_low_stock_items(self) -> List:
        return [
            item for item in self._inventory()
            if item.quantity_available <= ((item.product or item.raw_material).safety_stock or 0)
        ]

    def _inventory(self) -> List[Inventory]:
        return (
            self.db.query(Inventory)
            .options(joinedload(Inventory.product), joinedload(Inventory.raw_material))
            .filter(Inventory.product_id.isnot(None) | Inventory.raw_material_id.isnot(None))
            .all()
        )

    @staticmethod
    def _unit_value(item: Inventory) -> float:
        if item.product:
            return item.product.sales_price or 0.0
        return (item.raw_material.unit_cost or 0.0) if item.raw_material else 0.0

    def get_delayed_orders(self) -> List:
        return self.db.query(ProductionOrder).filter(ProductionOrder.status == "DELAYED").all()

    def get_pending_approvals(self) -> List:
        return self.db.query(PurchaseRequisition).filter(PurchaseRequisition.status == "PENDING_APPROVAL").all()

    def get_supplier_performance(self) -> List:
        return []
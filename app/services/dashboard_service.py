from app.repositories.dashboard_repository import DashboardRepository
from app.schemas.dashboard import KPIResponse, DashboardData, LowStockItem, DelayedOrder, PendingApproval, SupplierPerformance


class DashboardService:
    def __init__(self, db):
        self.dashboard_repository = DashboardRepository(db)
        self.db = db

    def get_kpis(self) -> KPIResponse:
        data = self.dashboard_repository.get_kpis()
        return KPIResponse(**data)

    def get_dashboard_data(self) -> DashboardData:
        kpis = self.get_kpis()
        low_stock_items = self.dashboard_repository.get_low_stock_items()
        delayed_orders = self.dashboard_repository.get_delayed_orders()
        pending_approvals = self.dashboard_repository.get_pending_approvals()
        supplier_performance = self.dashboard_repository.get_supplier_performance()

        return DashboardData(
            kpis=kpis,
            low_stock=[
                LowStockItem(
                    id=item.id,
                    item_name=item.product.name if item.product else item.raw_material.name if item.raw_material else "Unknown",
                    item_type="product" if item.product else "raw_material",
                    warehouse=item.warehouse.name if item.warehouse else "Unknown",
                    location=item.location,
                    quantity_on_hand=item.quantity_on_hand,
                    reorder_point=item.reorder_point if hasattr(item, 'reorder_point') else 0,
                    safety_stock=item.safety_stock if hasattr(item, 'safety_stock') else 0,
                )
                for item in low_stock_items
            ],
            delayed_orders=[
                DelayedOrder(
                    id=order.id,
                    order_number=order.order_number,
                    order_type="production",
                    status=order.status,
                    days_delayed=0,
                )
                for order in delayed_orders
            ],
            pending_approvals=[
                PendingApproval(
                    id=req.id,
                    requisition_number=req.requisition_number,
                    material_name=req.material_name or "Unknown",
                    quantity=req.quantity,
                    estimated_cost=req.estimated_cost,
                    requested_by="Unknown",
                    created_at=req.created_at,
                )
                for req in pending_approvals
            ],
            supplier_performance=supplier_performance,
        )
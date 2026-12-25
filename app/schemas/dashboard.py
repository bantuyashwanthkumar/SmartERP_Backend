from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime


class KPIResponse(BaseModel):
    total_sales_orders: int
    open_purchase_orders: int
    pending_approvals: int
    low_stock_items: int
    delayed_production_orders: int
    delayed_customer_orders: int
    supplier_on_time_delivery_rate: float
    inventory_turnover: float
    production_completion_rate: float
    inventory_valuation: float
    monthly_revenue: float
    pending_liabilities: float


class LowStockItem(BaseModel):
    id: int
    item_name: str
    item_type: str  # product or raw_material
    warehouse: str
    location: str
    quantity_on_hand: float
    reorder_point: float
    safety_stock: float


class DelayedOrder(BaseModel):
    id: int
    order_number: str
    order_type: str  # production or sales
    status: str
    due_date: Optional[datetime] = None
    days_delayed: int


class PendingApproval(BaseModel):
    id: int
    requisition_number: str
    material_name: str
    quantity: float
    estimated_cost: float
    requested_by: str
    created_at: datetime


class SupplierPerformance(BaseModel):
    supplier_name: str
    on_time_delivery_rate: float
    total_orders: int
    on_time_orders: int


class DashboardData(BaseModel):
    kpis: KPIResponse
    low_stock: List[LowStockItem]
    delayed_orders: List[DelayedOrder]
    pending_approvals: List[PendingApproval]
    supplier_performance: List[SupplierPerformance]

    model_config = ConfigDict(from_attributes=True)
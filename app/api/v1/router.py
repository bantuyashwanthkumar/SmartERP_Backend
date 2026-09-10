from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.users import router as users_router
from app.api.v1.roles import router as roles_router
from app.api.v1.products import router as products_router
from app.api.v1.raw_materials import router as raw_materials_router
from app.api.v1.suppliers import router as suppliers_router
from app.api.v1.warehouses import router as warehouses_router
from app.api.v1.inventory import router as inventory_router
from app.api.v1.sales_orders import router as sales_orders_router
from app.api.v1.purchase_requisitions import router as purchase_requisitions_router
from app.api.v1.purchase_orders import router as purchase_orders_router
from app.api.v1.goods_receipts import router as goods_receipts_router
from app.api.v1.production_orders import router as production_orders_router
from app.api.v1.bills_of_material import router as bills_of_material_router
from app.api.v1.work_orders import router as work_orders_router
from app.api.v1.quality_checks import router as quality_checks_router
from app.api.v1.invoices import router as invoices_router
from app.api.v1.audit_logs import router as audit_logs_router
from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.ai_assistant import router as ai_assistant_router

router = APIRouter()

router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
router.include_router(users_router, prefix="/users", tags=["Users"])
router.include_router(roles_router, prefix="/roles", tags=["Roles"])
router.include_router(products_router, prefix="/products", tags=["Products"])
router.include_router(raw_materials_router, prefix="/raw-materials", tags=["Raw Materials"])
router.include_router(suppliers_router, prefix="/suppliers", tags=["Suppliers"])
router.include_router(warehouses_router, prefix="/warehouses", tags=["Warehouses"])
router.include_router(inventory_router, prefix="/inventory", tags=["Inventory"])
router.include_router(sales_orders_router, prefix="/sales-orders", tags=["Sales Orders"])
router.include_router(purchase_requisitions_router, prefix="/purchase-requisitions", tags=["Purchase Requisitions"])
router.include_router(purchase_orders_router, prefix="/purchase-orders", tags=["Purchase Orders"])
router.include_router(goods_receipts_router, prefix="/goods-receipts", tags=["Goods Receipts"])
router.include_router(production_orders_router, prefix="/production-orders", tags=["Production Orders"])
router.include_router(bills_of_material_router, prefix="/bills-of-material", tags=["Bills of Material"])
router.include_router(work_orders_router, prefix="/work-orders", tags=["Work Orders"])
router.include_router(quality_checks_router, prefix="/quality-checks", tags=["Quality Checks"])
router.include_router(invoices_router, prefix="/invoices", tags=["Invoices"])
router.include_router(audit_logs_router, prefix="/audit-logs", tags=["Audit Logs"])
router.include_router(dashboard_router, prefix="/dashboard", tags=["Dashboard"])
router.include_router(ai_assistant_router, prefix="/ai", tags=["AI Assistant"])
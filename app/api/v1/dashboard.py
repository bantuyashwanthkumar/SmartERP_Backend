from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.dashboard_service import DashboardService
from app.schemas.dashboard import DashboardData, KPIResponse
from app.core.dependencies import get_current_user

router = APIRouter()


@router.get("/kpis", response_model=KPIResponse)
def get_kpis(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = DashboardService(db)
    return service.get_kpis()


@router.get("/low-stock")
def get_low_stock(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = DashboardService(db)
    data = service.get_dashboard_data()
    return {"low_stock": data.low_stock}


@router.get("/delayed-orders")
def get_delayed_orders(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = DashboardService(db)
    data = service.get_dashboard_data()
    return {"delayed_orders": data.delayed_orders}


@router.get("/pending-approvals")
def get_pending_approvals(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = DashboardService(db)
    data = service.get_dashboard_data()
    return {"pending_approvals": data.pending_approvals}


@router.get("/supplier-performance")
def get_supplier_performance(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = DashboardService(db)
    data = service.get_dashboard_data()
    return {"supplier_performance": data.supplier_performance}


@router.get("/", response_model=DashboardData)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    service = DashboardService(db)
    return service.get_dashboard_data()
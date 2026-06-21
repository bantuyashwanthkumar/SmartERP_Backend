from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.session import engine, Base
import app.models.user
import app.models.role
import app.models.product
import app.models.raw_material
import app.models.supplier
import app.models.warehouse
import app.models.inventory
import app.models.inventory_transaction
import app.models.sales_order
import app.models.sales_order_line
import app.models.purchase_requisition
import app.models.purchase_requisition_line
import app.models.purchase_order
import app.models.purchase_order_line
import app.models.goods_receipt
import app.models.goods_receipt_line
import app.models.bill_of_material
import app.models.production_order
import app.models.production_order_material
import app.models.work_order
import app.models.quality_check
import app.models.invoice
import app.models.payment
import app.models.audit_log
import app.models.ai_conversation
import app.models.ai_recommendation
from app.api.v1.router import router as api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Automatically create database tables on startup
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="SmartERP API",
    description="AI-Assisted Manufacturing ERP",
    version="1.0.0",
    lifespan=lifespan,
)

cors_origins = (
    [origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()]
    if isinstance(settings.CORS_ORIGINS, str)
    else settings.CORS_ORIGINS
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "SmartERP API"}

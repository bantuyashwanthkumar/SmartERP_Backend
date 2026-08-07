from typing import Optional, List
from app.models.purchase_requisition import PurchaseRequisition
from app.models.purchase_order import PurchaseOrder
from app.repositories.base_repository import BaseRepository
from sqlalchemy.orm import Session


class ProcurementRepository(BaseRepository[PurchaseRequisition]):
    def __init__(self, db: Session):
        super().__init__(PurchaseRequisition, db)

    def get_by_number(self, requisition_number: str) -> Optional[PurchaseRequisition]:
        return (
            self.db.query(PurchaseRequisition)
            .filter(PurchaseRequisition.requisition_number == requisition_number)
            .first()
        )

    def get_pending_approval(self) -> List[PurchaseRequisition]:
        return (
            self.db.query(PurchaseRequisition)
            .filter(PurchaseRequisition.status == "PENDING_APPROVAL")
            .all()
        )


class PurchaseOrderRepository(BaseRepository[PurchaseOrder]):
    def __init__(self, db: Session):
        super().__init__(PurchaseOrder, db)

    def get_by_number(self, order_number: str) -> Optional[PurchaseOrder]:
        return (
            self.db.query(PurchaseOrder)
            .filter(PurchaseOrder.order_number == order_number)
            .first()
        )
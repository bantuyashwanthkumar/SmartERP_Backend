from typing import Optional, List
from app.models.sales_order import SalesOrder
from app.repositories.base_repository import BaseRepository
from sqlalchemy.orm import Session


class SalesRepository(BaseRepository[SalesOrder]):
    def __init__(self, db: Session):
        super().__init__(SalesOrder, db)

    def get_by_number(self, order_number: str) -> Optional[SalesOrder]:
        return (
            self.db.query(SalesOrder)
            .filter(SalesOrder.order_number == order_number)
            .first()
        )
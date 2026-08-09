from typing import Optional, List
from app.models.production_order import ProductionOrder
from app.repositories.base_repository import BaseRepository
from sqlalchemy.orm import Session


class ProductionRepository(BaseRepository[ProductionOrder]):
    def __init__(self, db: Session):
        super().__init__(ProductionOrder, db)

    def get_by_number(self, order_number: str) -> Optional[ProductionOrder]:
        return (
            self.db.query(ProductionOrder)
            .filter(ProductionOrder.order_number == order_number)
            .first()
        )

    def get_delayed(self) -> List[ProductionOrder]:
        return (
            self.db.query(ProductionOrder)
            .filter(ProductionOrder.status == "DELAYED")
            .all()
        )
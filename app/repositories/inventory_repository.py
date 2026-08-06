from typing import Optional, List
from app.models.inventory import Inventory
from app.repositories.base_repository import BaseRepository
from sqlalchemy.orm import Session


class InventoryRepository(BaseRepository[Inventory]):
    def __init__(self, db: Session):
        super().__init__(Inventory, db)

    def get_by_product_and_warehouse(
        self, product_id: int, warehouse_id: int
    ) -> Optional[Inventory]:
        return (
            self.db.query(Inventory)
            .filter(
                Inventory.product_id == product_id,
                Inventory.warehouse_id == warehouse_id,
            )
            .first()
        )

    def get_by_raw_material_and_warehouse(
        self, raw_material_id: int, warehouse_id: int
    ) -> Optional[Inventory]:
        return (
            self.db.query(Inventory)
            .filter(
                Inventory.raw_material_id == raw_material_id,
                Inventory.warehouse_id == warehouse_id,
            )
            .first()
        )

    def get_low_stock(self, db: Session) -> List[Inventory]:
        return db.query(Inventory).filter(
            Inventory.quantity_on_hand <= Inventory.quantity_reserved + 10
        ).all()
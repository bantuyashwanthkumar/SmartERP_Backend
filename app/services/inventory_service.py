from fastapi import HTTPException, status
from app.models.inventory import Inventory
from app.models.inventory_transaction import InventoryTransaction
from app.models.product import Product
from app.models.raw_material import RawMaterial
from app.models.warehouse import Warehouse
from app.repositories.inventory_repository import InventoryRepository
from app.schemas.inventory import InventoryCreate, InventoryUpdate, InventoryAdjust


class InventoryService:
    def __init__(self, db):
        self.inventory_repository = InventoryRepository(db)
        self.db = db

    def get_inventory(self, skip: int = 0, limit: int = 100):
        return self.inventory_repository.get_all(skip=skip, limit=limit)

    def get_inventory_item(self, inventory_id: int):
        item = self.inventory_repository.get(inventory_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Inventory item not found",
            )
        return item

    def create_inventory_item(self, inventory_data: InventoryCreate):
        item = Inventory(**inventory_data.model_dump())
        return self.inventory_repository.create(item)

    def update_inventory_item(self, inventory_id: int, inventory_data: InventoryUpdate):
        item = self.get_inventory_item(inventory_id)
        update_data = inventory_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(item, key, value)
        self.db.commit()
        self.db.refresh(item)
        return item

    def adjust_inventory(self, adjust_data: InventoryAdjust):
        item = self.inventory_repository.get(adjust_data.inventory_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Inventory item not found",
            )

        if adjust_data.adjustment_type == "IN":
            item.quantity_on_hand += adjust_data.quantity
        elif adjust_data.adjustment_type == "OUT":
            if item.quantity_on_hand < adjust_data.quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Insufficient stock",
                )
            item.quantity_on_hand -= adjust_data.quantity
        elif adjust_data.adjustment_type == "ADJUST":
            item.quantity_on_hand = adjust_data.quantity

        self.db.commit()
        self.db.refresh(item)

        # Create transaction record
        transaction = InventoryTransaction(
            inventory_id=item.id,
            transaction_type=adjust_data.adjustment_type,
            quantity=adjust_data.quantity,
            reference_type=adjust_data.reference_type,
            reference_id=adjust_data.reference_id,
            notes=adjust_data.notes,
        )
        self.db.add(transaction)
        self.db.commit()
        return item

    def get_low_stock(self):
        return self.inventory_repository.get_low_stock(self.db)

    def get_available_quantity(self, material_id: int) -> float:
        items = self.db.query(Inventory).filter(
            Inventory.raw_material_id == material_id
        ).all()
        return sum(item.quantity_available for item in items)
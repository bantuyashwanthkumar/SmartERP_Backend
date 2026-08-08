from typing import Optional
from app.models.product import Product
from app.repositories.base_repository import BaseRepository
from sqlalchemy.orm import Session


class ProductRepository(BaseRepository[Product]):
    def __init__(self, db: Session):
        super().__init__(Product, db)

    def get_by_sku(self, sku: str) -> Optional[Product]:
        return self.db.query(Product).filter(Product.sku == sku).first()
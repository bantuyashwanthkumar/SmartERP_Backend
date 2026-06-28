from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.db.session import Base


class GoodsReceiptLine(Base):
    __tablename__ = "goods_receipt_lines"

    id = Column(Integer, primary_key=True, index=True)
    receipt_id = Column(Integer, ForeignKey("goods_receipts.id"), nullable=False)
    material_id = Column(Integer, nullable=True)
    material_name = Column(String, nullable=True)
    quantity_received = Column(Float, nullable=False)
    quantity_accepted = Column(Float, default=0.0)
    quantity_rejected = Column(Float, default=0.0)

    receipt = relationship("GoodsReceipt", back_populates="lines")
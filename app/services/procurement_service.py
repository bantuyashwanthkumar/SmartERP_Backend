from fastapi import HTTPException, status
from app.models.purchase_requisition import PurchaseRequisition
from app.models.purchase_requisition_line import PurchaseRequisitionLine
from app.models.production_order import ProductionOrder
from app.models.raw_material import RawMaterial
from app.models.supplier import Supplier
from app.models.purchase_order import PurchaseOrder
from app.models.purchase_order_line import PurchaseOrderLine
from app.services.inventory_service import InventoryService
from app.repositories.procurement_repository import ProcurementRepository, PurchaseOrderRepository
from app.core.exceptions import BusinessRuleError, NotFoundError
from app.schemas.purchase_requisition import PurchaseRequisitionCreate, RequisitionAction
from app.schemas.purchase_order import PurchaseOrderCreate, OrderAction
import uuid
from datetime import datetime, timedelta, timezone


class ProcurementService:
    def __init__(self, db):
        self.procurement_repository = ProcurementRepository(db)
        self.purchase_order_repository = PurchaseOrderRepository(db)
        self.inventory_service = InventoryService(db)
        self.db = db

    def create_requisition(self, requisition_data: PurchaseRequisitionCreate, requested_by: int = None):
        material_name = requisition_data.material_name
        estimated_cost = requisition_data.estimated_cost
        if requisition_data.material_id is not None:
            material = self.db.get(RawMaterial, requisition_data.material_id)
            if not material:
                raise NotFoundError("Raw material not found")
            material_name = material_name or material.name
            estimated_cost = estimated_cost or requisition_data.quantity * material.unit_cost

        production_order_id = None
        if requisition_data.production_order_number:
            production_order = self.db.query(ProductionOrder).filter(
                ProductionOrder.order_number == requisition_data.production_order_number
            ).first()
            if not production_order:
                raise NotFoundError("Production order not found")
            production_order_id = production_order.id

        requisition = PurchaseRequisition(
            requisition_number=f"PR-{uuid.uuid4().hex[:8].upper()}",
            production_order_id=production_order_id,
            material_id=requisition_data.material_id,
            material_name=material_name,
            quantity=requisition_data.quantity,
            estimated_cost=estimated_cost,
            required_date=requisition_data.required_date,
            reason=requisition_data.reason,
            status="PENDING_APPROVAL",
            requested_by=requested_by,
        )
        for line in requisition_data.lines:
            requisition.lines.append(PurchaseRequisitionLine(
                material_id=line.material_id,
                material_name=line.material_name,
                quantity=line.quantity,
                estimated_unit_cost=line.estimated_unit_cost,
                line_total=line.quantity * line.estimated_unit_cost,
            ))
        self.db.add(requisition)
        self.db.commit()
        self.db.refresh(requisition)
        return requisition

    def get_requisitions(self, skip: int = 0, limit: int = 100):
        return self.procurement_repository.get_all(skip=skip, limit=limit)

    def get_requisition(self, requisition_id: int):
        requisition = self.procurement_repository.get(requisition_id)
        if not requisition:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Purchase requisition not found",
            )
        return requisition

    def approve_requisition(self, requisition_id: int, approver, action: RequisitionAction):
        requisition = self.get_requisition(requisition_id)
        if requisition.status != "PENDING_APPROVAL":
            raise BusinessRuleError("Only pending requisitions can be approved.")
        if approver.role != "PURCHASE_MANAGER":
            raise BusinessRuleError("Only purchase managers can approve requisitions.")
        requisition.status = "APPROVED"
        requisition.approved_by = approver.id
        requisition.approved_at = datetime.now(timezone.utc)
        requisition.approver_comments = action.approver_comments
        self.db.commit()
        self.db.refresh(requisition)
        return requisition

    def reject_requisition(self, requisition_id: int, approver, action: RequisitionAction):
        requisition = self.get_requisition(requisition_id)
        if requisition.status != "PENDING_APPROVAL":
            raise BusinessRuleError("Only pending requisitions can be rejected.")
        if approver.role != "PURCHASE_MANAGER":
            raise BusinessRuleError("Only purchase managers can reject requisitions.")
        requisition.status = "REJECTED"
        requisition.approved_by = approver.id
        requisition.approved_at = datetime.now(timezone.utc)
        requisition.approver_comments = action.approver_comments
        self.db.commit()
        self.db.refresh(requisition)
        return requisition

    def create_requisition_from_shortage(
        self,
        production_order_id: int,
        material_id: int,
        required_quantity: float,
        material_name: str,
    ):
        available = self.inventory_service.get_available_quantity(material_id)
        shortage = required_quantity - available
        if shortage <= 0:
            raise BusinessRuleError("No material shortage found.")

        requisition = PurchaseRequisition(
            requisition_number=f"PR-{uuid.uuid4().hex[:8].upper()}",
            production_order_id=production_order_id,
            material_id=material_id,
            material_name=material_name,
            quantity=shortage,
            status="PENDING_APPROVAL",
            reason=f"Shortage for Production Order {production_order_id}",
        )
        return self.procurement_repository.create(requisition)

    def create_purchase_order(self, po_data: PurchaseOrderCreate, created_by: int = None):
        supplier = None
        if po_data.supplier_id is not None:
            supplier = self.db.get(Supplier, po_data.supplier_id)
            if not supplier:
                raise NotFoundError("Supplier not found")

        po = PurchaseOrder(
            order_number=f"PO-{uuid.uuid4().hex[:8].upper()}",
            requisition_id=po_data.requisition_id,
            supplier_id=po_data.supplier_id,
            supplier_name=po_data.supplier_name or (supplier.name if supplier else None),
            expected_delivery=po_data.expected_delivery,
            notes=po_data.notes,
            status="DRAFT",
            created_by=created_by,
        )
        if po.expected_delivery is None and supplier:
            po.expected_delivery = datetime.now(timezone.utc) + timedelta(days=supplier.lead_time_days)

        for line in po_data.lines:
            po.lines.append(PurchaseOrderLine(
                material_id=line.material_id,
                material_name=line.material_name,
                quantity=line.quantity,
                unit_price=line.unit_price,
                line_total=line.quantity * line.unit_price,
            ))

        if po_data.requisition_id is not None:
            requisition = self.get_requisition(po_data.requisition_id)
            if requisition.status != "APPROVED":
                raise BusinessRuleError("Only approved requisitions can be converted to a purchase order.")
            if not po.lines:
                po.lines.append(PurchaseOrderLine(
                    material_id=requisition.material_id,
                    material_name=requisition.material_name,
                    quantity=requisition.quantity,
                    unit_price=requisition.estimated_cost / requisition.quantity,
                    line_total=requisition.estimated_cost,
                ))
            requisition.status = "CONVERTED"

        po.total_amount = sum(line.line_total for line in po.lines)
        self.db.add(po)
        self.db.commit()
        self.db.refresh(po)
        return po

    def get_purchase_orders(self, skip: int = 0, limit: int = 100):
        return self.purchase_order_repository.get_all(skip=skip, limit=limit)

    def get_purchase_order(self, po_id: int):
        po = self.purchase_order_repository.get(po_id)
        if not po:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Purchase order not found",
            )
        return po

    def send_purchase_order(self, po_id: int, notes: str = None):
        po = self.get_purchase_order(po_id)
        if po.status != "DRAFT":
            raise BusinessRuleError("Only draft purchase orders can be sent.")
        po.status = "SENT"
        if notes:
            po.notes = notes
        self.db.commit()
        self.db.refresh(po)
        return po

    def receive_purchase_order(self, po_id: int, notes: str = None):
        po = self.get_purchase_order(po_id)
        if po.status not in ["SENT", "CONFIRMED", "SHIPPED"]:
            raise BusinessRuleError("Only sent/confirmed/shipped purchase orders can be received.")
        po.status = "RECEIVED"
        if notes:
            po.notes = notes
        self.db.commit()
        self.db.refresh(po)
        return po
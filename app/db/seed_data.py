"""Seed demo data for SmartERP."""
from sqlalchemy.orm import Session
from app.db.session import SessionLocal, engine, Base
import app.main  # noqa: F401  registers every model
from app.models.bill_of_material import BillOfMaterial
from app.models.inventory import Inventory
from app.models.user import User
from app.models.role import Role
from app.models.warehouse import Warehouse
from app.models.supplier import Supplier
from app.models.product import Product
from app.models.raw_material import RawMaterial
from app.core.security import get_password_hash


def seed_roles(db: Session):
    roles = [
        Role(name="ADMIN", description="System administrator with full access"),
        Role(name="SALES_USER", description="Sales user - can create orders and ship"),
        Role(name="PRODUCTION_PLANNER", description="Production planner"),
        Role(name="PURCHASE_MANAGER", description="Purchase manager - approves requisitions"),
        Role(name="BUYER", description="Buyer - creates purchase orders"),
        Role(name="WAREHOUSE_USER", description="Warehouse user - receives and picks"),
        Role(name="QUALITY_USER", description="Quality control user"),
        Role(name="FINANCE_USER", description="Finance user - invoices and payments"),
    ]
    for role in roles:
        existing = db.query(Role).filter(Role.name == role.name).first()
        if not existing:
            db.add(role)
    db.commit()
    print("Roles seeded")


def seed_users(db: Session):
    admin_role = db.query(Role).filter(Role.name == "ADMIN").first()
    planner_role = db.query(Role).filter(Role.name == "PRODUCTION_PLANNER").first()
    manager_role = db.query(Role).filter(Role.name == "PURCHASE_MANAGER").first()
    warehouse_role = db.query(Role).filter(Role.name == "WAREHOUSE_USER").first()

    users = [
        {
            "full_name": "System Admin",
            "email": "admin@smarterp.com",
            "password": "Admin@123",
            "role": "ADMIN",
        },
        {
            "full_name": "Production Planner",
            "email": "planner@smarterp.com",
            "password": "Planner@123",
            "role": "PRODUCTION_PLANNER",
        },
        {
            "full_name": "Purchase Manager",
            "email": "manager@smarterp.com",
            "password": "Manager@123",
            "role": "PURCHASE_MANAGER",
        },
        {
            "full_name": "Warehouse User",
            "email": "warehouse@smarterp.com",
            "password": "Warehouse@123",
            "role": "WAREHOUSE_USER",
        },
        {
            "full_name": "Sales User",
            "email": "sales@smarterp.com",
            "password": "Sales@123",
            "role": "SALES_USER",
        },
        {
            "full_name": "Buyer",
            "email": "buyer@smarterp.com",
            "password": "Buyer@123",
            "role": "BUYER",
        },
        {
            "full_name": "Quality Inspector",
            "email": "quality@smarterp.com",
            "password": "Quality@123",
            "role": "QUALITY_USER",
        },
        {
            "full_name": "Finance User",
            "email": "finance@smarterp.com",
            "password": "Finance@123",
            "role": "FINANCE_USER",
        },
    ]
    for user_data in users:
        existing = db.query(User).filter(User.email == user_data["email"]).first()
        if not existing:
            user = User(
                full_name=user_data["full_name"],
                email=user_data["email"],
                hashed_password=get_password_hash(user_data["password"]),
                role=user_data["role"],
            )
            db.add(user)
    db.commit()
    print("Users seeded")


def seed_warehouses(db: Session):
    warehouses = [
        Warehouse(name="Main Warehouse", code="WH-001", location="Building A", manager_name="Warehouse Manager", phone="555-0101"),
        Warehouse(name="East Warehouse", code="WH-002", location="Building B", manager_name="East Manager", phone="555-0102"),
    ]
    for wh in warehouses:
        existing = db.query(Warehouse).filter(Warehouse.code == wh.code).first()
        if not existing:
            db.add(wh)
    db.commit()
    print("Warehouses seeded")


def seed_suppliers(db: Session):
    suppliers = [
        Supplier(name="ABC Materials", contact_person="John Smith", email="john@abcmaterials.com", phone="555-0201", address="123 Industrial Ave", lead_time_days=7, on_time_delivery_rate=95.0),
        Supplier(name="XYZ Supplies", contact_person="Jane Doe", email="jane@xyzsupplies.com", phone="555-0202", address="456 Supply Rd", lead_time_days=14, on_time_delivery_rate=88.0),
    ]
    for sup in suppliers:
        existing = db.query(Supplier).filter(Supplier.name == sup.name).first()
        if not existing:
            db.add(sup)
    db.commit()
    print("Suppliers seeded")


def seed_products(db: Session):
    products = [
        Product(name="Product A", sku="PROD-A", description="Finished product A", unit_of_measure="units", category="Finished Goods", sales_price=100.0, reorder_point=50.0, safety_stock=20.0),
        Product(name="Product B", sku="PROD-B", description="Finished product B", unit_of_measure="units", category="Finished Goods", sales_price=150.0, reorder_point=30.0, safety_stock=10.0),
    ]
    for prod in products:
        existing = db.query(Product).filter(Product.sku == prod.sku).first()
        if not existing:
            db.add(prod)
    db.commit()
    print("Products seeded")


def seed_raw_materials(db: Session):
    materials = [
        RawMaterial(name="Raw Material X", sku="RM-X", description="Raw material X", unit_of_measure="units", category="Raw Material", unit_cost=10.0, reorder_point=100.0, safety_stock=50.0),
        RawMaterial(name="Raw Material Y", sku="RM-Y", description="Raw material Y", unit_of_measure="units", category="Raw Material", unit_cost=15.0, reorder_point=80.0, safety_stock=30.0),
    ]
    for mat in materials:
        existing = db.query(RawMaterial).filter(RawMaterial.sku == mat.sku).first()
        if not existing:
            db.add(mat)
    db.commit()
    print("Raw materials seeded")


def seed_bills_of_material(db: Session):
    if db.query(BillOfMaterial).count():
        return
    products = {p.sku: p.id for p in db.query(Product).all()}
    materials = {m.sku: m.id for m in db.query(RawMaterial).all()}
    for product_sku, material_sku, quantity in [
        ("PROD-A", "RM-X", 2), ("PROD-A", "RM-Y", 1), ("PROD-B", "RM-Y", 3),
    ]:
        db.add(BillOfMaterial(
            product_id=products[product_sku],
            raw_material_id=materials[material_sku],
            quantity_required=quantity,
        ))
    db.commit()
    print("Bills of material seeded")


def seed_inventory(db: Session):
    if db.query(Inventory).count():
        return
    warehouse = db.query(Warehouse).filter(Warehouse.code == "WH-001").first()
    products = {p.sku: p.id for p in db.query(Product).all()}
    materials = {m.sku: m.id for m in db.query(RawMaterial).all()}
    db.add_all([
        Inventory(product_id=products["PROD-A"], warehouse_id=warehouse.id, location="A-01", quantity_on_hand=100, quantity_reserved=0),
        Inventory(product_id=products["PROD-B"], warehouse_id=warehouse.id, location="A-02", quantity_on_hand=60, quantity_reserved=0),
        Inventory(raw_material_id=materials["RM-X"], warehouse_id=warehouse.id, location="B-01", quantity_on_hand=400, quantity_reserved=0),
        Inventory(raw_material_id=materials["RM-Y"], warehouse_id=warehouse.id, location="B-02", quantity_on_hand=25, quantity_reserved=0),
    ])
    db.commit()
    print("Inventory seeded")


def seed_all():
    db = SessionLocal()
    try:
        Base.metadata.create_all(bind=engine)
        seed_roles(db)
        seed_users(db)
        seed_warehouses(db)
        seed_suppliers(db)
        seed_products(db)
        seed_raw_materials(db)
        seed_bills_of_material(db)
        seed_inventory(db)
        print("\nSeed data completed successfully!")
    finally:
        db.close()


if __name__ == "__main__":
    seed_all()
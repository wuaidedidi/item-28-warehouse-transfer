from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import Select, and_, func, select
from sqlalchemy.orm import Session, selectinload

from app.core.security import hash_password, verify_password
from app.models.catalog import Material, Supplier
from app.models.flow import AdjustmentLog, InboundRecord, InventoryCheck, OutboundRecord, StockWarning, TransferRequest
from app.models.user import User
from app.services.common import now_utc


def ensure_warnings(db: Session) -> None:
    materials = db.execute(select(Material)).scalars().all()
    for material in materials:
        warning = db.execute(select(StockWarning).where(StockWarning.material_id == material.id)).scalar_one_or_none()
        if material.stock_qty <= material.min_stock_qty:
            if warning:
                warning.current_qty = material.stock_qty
                warning.threshold_qty = material.min_stock_qty
                warning.status = "待处理"
            else:
                db.add(
                    StockWarning(
                        material_id=material.id,
                        warning_level="低库存",
                        current_qty=material.stock_qty,
                        threshold_qty=material.min_stock_qty,
                        status="待处理",
                    )
                )
        elif warning:
            warning.current_qty = material.stock_qty
            warning.threshold_qty = material.min_stock_qty
            warning.status = "已解除"
    db.flush()


def upsert_admin(db: Session, password: str = "123456") -> User:
    admin = db.execute(select(User).where(User.user_name == "admin")).scalar_one_or_none()
    hashed = hash_password(password)
    if not admin:
        admin = User(
            user_name="admin",
            display_name="系统管理员",
            password_hash=hashed,
            role="admin",
            status=True,
            phone="13800000000",
            email="admin@example.com",
        )
        db.add(admin)
        db.flush()
        return admin
    changed = False
    if admin.display_name != "系统管理员":
        admin.display_name = "系统管理员"
        changed = True
    if admin.role != "admin":
        admin.role = "admin"
        changed = True
    if not admin.status:
        admin.status = True
        changed = True
    if not verify_password(password, admin.password_hash):
        admin.password_hash = hashed
        changed = True
    if changed:
        db.flush()
    return admin


def seed_demo_data(db: Session) -> None:
    upsert_admin(db)

    def ensure_supplier(name, contact_name, phone):
        item = db.execute(select(Supplier).where(Supplier.name == name)).scalar_one_or_none()
        if not item:
            item = Supplier(name=name, contact_name=contact_name, contact_phone=phone, address="仓储园区 1 号")
            db.add(item)
            db.flush()
        return item

    supplier_a = ensure_supplier("华源物资", "李工", "13800001111")
    supplier_b = ensure_supplier("启航供应链", "王经理", "13800002222")

    def ensure_material(code, name, category, unit, supplier, stock, min_stock, location, cost):
        item = db.execute(select(Material).where(Material.material_code == code)).scalar_one_or_none()
        if not item:
            item = Material(
                material_code=code,
                material_name=name,
                category=category,
                spec="标准规格",
                unit=unit,
                supplier_id=supplier.id,
                stock_qty=stock,
                min_stock_qty=min_stock,
                location=location,
                cost_price=cost,
                status="启用",
            )
            db.add(item)
            db.flush()
        return item

    mat1 = ensure_material("MAT-001", "防水电缆", "电气", "米", supplier_a, 320, 120, "A-01", Decimal("12.50"))
    mat2 = ensure_material("MAT-002", "安全帽", "劳保", "顶", supplier_b, 86, 100, "B-02", Decimal("38.00"))
    mat3 = ensure_material("MAT-003", "移动脚手架", "工具", "套", supplier_a, 12, 15, "C-03", Decimal("680.00"))

    project_user = db.execute(select(User).where(User.user_name == "project01")).scalar_one_or_none()
    if not project_user:
        project_user = User(
            user_name="project01",
            display_name="项目负责人张工",
            password_hash=hash_password("123456"),
            role="project",
            status=True,
            phone="13900003333",
            email="project01@example.com",
        )
        db.add(project_user)
        db.flush()

    warehouse_user = db.execute(select(User).where(User.user_name == "warehouse01")).scalar_one_or_none()
    if not warehouse_user:
        warehouse_user = User(
            user_name="warehouse01",
            display_name="仓库管理员王姐",
            password_hash=hash_password("123456"),
            role="warehouse",
            status=True,
            phone="13900004444",
            email="warehouse01@example.com",
        )
        db.add(warehouse_user)
        db.flush()

    recipient_user = db.execute(select(User).where(User.user_name == "staff01")).scalar_one_or_none()
    if not recipient_user:
        recipient_user = User(
            user_name="staff01",
            display_name="领用人陈工",
            password_hash=hash_password("123456"),
            role="recipient",
            status=True,
            phone="13900005555",
            email="staff01@example.com",
        )
        db.add(recipient_user)
        db.flush()

    has_inbound_seed = db.execute(
        select(InboundRecord.id).where(InboundRecord.record_no == "IN-20260509-001")
    ).first()
    if not has_inbound_seed:
        db.add_all(
            [
                InboundRecord(
                    record_no="IN-20260509-001",
                    material_id=mat1.id,
                    supplier_id=supplier_a.id,
                    batch_no="BATCH-001",
                    quantity=120,
                    unit_price=Decimal("12.00"),
                    warehouse_location="A-01",
                    receiver_name="仓库管理员王姐",
                    inbound_date=datetime(2026, 5, 8, 9, 30, tzinfo=timezone.utc),
                    remark="项目采购入库",
                ),
                InboundRecord(
                    record_no="IN-20260509-002",
                    material_id=mat2.id,
                    supplier_id=supplier_b.id,
                    batch_no="BATCH-002",
                    quantity=40,
                    unit_price=Decimal("37.50"),
                    warehouse_location="B-02",
                    receiver_name="仓库管理员王姐",
                    inbound_date=datetime(2026, 5, 9, 10, 10, tzinfo=timezone.utc),
                    remark="补货入库",
                ),
            ]
        )

    has_transfer_seed = db.execute(
        select(TransferRequest.id).where(TransferRequest.request_no == "TR-20260509-001")
    ).first()
    if not has_transfer_seed:
        req = TransferRequest(
            request_no="TR-20260509-001",
            project_name="东区设备安装",
            material_id=mat2.id,
            quantity=20,
            requested_by_id=project_user.id,
            requested_by_name=project_user.display_name,
            recipient_name=recipient_user.display_name,
            usage_scene="现场施工",
            reason="首批施工配发",
            status="待审批",
        )
        db.add(req)
        db.flush()

    has_check_seed = db.execute(
        select(InventoryCheck.id).where(InventoryCheck.check_no == "IC-20260509-001")
    ).first()
    if not has_check_seed:
        check = InventoryCheck(
            check_no="IC-20260509-001",
            check_title="五月例行盘点",
            check_scope="A区与B区仓位",
            checked_by_id=warehouse_user.id,
            checked_by_name=warehouse_user.display_name,
            check_date=datetime(2026, 5, 9, 14, 0, tzinfo=timezone.utc),
            status="已登记",
            remark="盘点时发现安全帽差异",
        )
        db.add(check)
        db.flush()
        has_adjustment_seed = db.execute(
            select(AdjustmentLog.id).where(AdjustmentLog.adjustment_no == "ADJ-20260509-001")
        ).first()
        if not has_adjustment_seed:
            db.add(
                AdjustmentLog(
                    adjustment_no="ADJ-20260509-001",
                    inventory_check_id=check.id,
                    material_id=mat2.id,
                    material_name=mat2.material_name,
                    expected_qty=mat2.stock_qty,
                    counted_qty=92,
                    difference_qty=6,
                    status="待审核",
                    remark="盘点短少，待仓库管理员审核",
                )
            )

    ensure_warnings(db)

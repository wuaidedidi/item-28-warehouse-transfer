from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.security import hash_password, verify_password
from app.models.catalog import Material, Supplier
from app.models.flow import AdjustmentLog, InboundRecord, InventoryCheck, OutboundRecord, StockWarning, TransferRequest
from app.models.user import User
from app.services.common import now_utc
from app.services.formatters import adjustment_dict, inbound_dict, material_dict, outbound_dict, supplier_dict, transfer_dict, warning_dict
from app.services.inventory_service import ensure_warnings


def ensure_material_exists(db: Session, material_id: int) -> Material:
    material = db.get(Material, material_id)
    if not material:
        raise HTTPException(status_code=200, detail="物资不存在")
    return material


def list_suppliers(db: Session, keyword: str | None = None):
    query = select(Supplier).order_by(Supplier.id.desc())
    if keyword:
        like = f"%{keyword.strip()}%"
        query = query.where(Supplier.name.like(like))
    return [supplier_dict(item) for item in db.execute(query).scalars().all()]


def create_supplier(db: Session, payload):
    if db.execute(select(Supplier).where(Supplier.name == payload.name)).scalar_one_or_none():
        raise HTTPException(status_code=200, detail="供应商名称已存在")
    item = Supplier(
        name=payload.name,
        contact_name=payload.contact_name,
        contact_phone=payload.contact_phone,
        address=payload.address,
        notes=payload.notes,
    )
    db.add(item)
    db.flush()
    return supplier_dict(item)


def update_supplier(db: Session, supplier_id: int, payload):
    item = db.get(Supplier, supplier_id)
    if not item:
        raise HTTPException(status_code=200, detail="供应商不存在")
    exists = db.execute(select(Supplier).where(Supplier.name == payload.name, Supplier.id != supplier_id)).scalar_one_or_none()
    if exists:
        raise HTTPException(status_code=200, detail="供应商名称已存在")
    item.name = payload.name
    item.contact_name = payload.contact_name
    item.contact_phone = payload.contact_phone
    item.address = payload.address
    item.notes = payload.notes
    db.flush()
    return supplier_dict(item)


def delete_supplier(db: Session, supplier_id: int):
    item = db.get(Supplier, supplier_id)
    if not item:
        raise HTTPException(status_code=200, detail="供应商不存在")
    material_count = db.execute(select(func.count()).select_from(Material).where(Material.supplier_id == supplier_id)).scalar_one()
    if material_count:
        raise HTTPException(status_code=200, detail=f"该供应商下有 {material_count} 个物资，无法删除")
    db.delete(item)


def list_materials(db: Session, keyword: str | None = None, page: int = 1, page_size: int = 10):
    query = select(Material).options(selectinload(Material.supplier)).order_by(Material.id.desc())
    if keyword:
        like = f"%{keyword.strip()}%"
        query = query.where(
            Material.material_name.like(like)
            | Material.material_code.like(like)
            | Material.category.like(like)
        )
    total = db.execute(select(func.count()).select_from(query.subquery())).scalar_one()
    items = db.execute(query.offset((page - 1) * page_size).limit(page_size)).scalars().all()
    return total, [material_dict(item) for item in items]


def create_material(db: Session, payload):
    if db.execute(select(Material).where(Material.material_code == payload.material_code)).scalar_one_or_none():
        raise HTTPException(status_code=200, detail="物资编码已存在")
    material = Material(
        material_code=payload.material_code,
        material_name=payload.material_name,
        category=payload.category,
        spec=payload.spec,
        unit=payload.unit,
        supplier_id=payload.supplier_id,
        stock_qty=payload.stock_qty,
        min_stock_qty=payload.min_stock_qty,
        location=payload.location,
        cost_price=payload.cost_price,
        status=payload.status,
    )
    db.add(material)
    db.flush()
    ensure_warnings(db)
    return material_dict(material)


def update_material(db: Session, material_id: int, payload):
    material = ensure_material_exists(db, material_id)
    material.material_name = payload.material_name
    material.category = payload.category
    material.spec = payload.spec
    material.unit = payload.unit
    material.supplier_id = payload.supplier_id
    material.stock_qty = payload.stock_qty
    material.min_stock_qty = payload.min_stock_qty
    material.location = payload.location
    material.cost_price = payload.cost_price
    material.status = payload.status
    db.flush()
    ensure_warnings(db)
    return material_dict(material)


def delete_material(db: Session, material_id: int):
    material = ensure_material_exists(db, material_id)
    related_counts = [
        db.execute(select(func.count()).select_from(InboundRecord).where(InboundRecord.material_id == material_id)).scalar_one(),
        db.execute(select(func.count()).select_from(TransferRequest).where(TransferRequest.material_id == material_id)).scalar_one(),
        db.execute(select(func.count()).select_from(OutboundRecord).where(OutboundRecord.material_id == material_id)).scalar_one(),
        db.execute(select(func.count()).select_from(StockWarning).where(StockWarning.material_id == material_id)).scalar_one(),
        db.execute(select(func.count()).select_from(AdjustmentLog).where(AdjustmentLog.material_id == material_id)).scalar_one(),
    ]
    if any(related_counts):
        raise HTTPException(status_code=200, detail="该物资存在关联记录，无法删除")
    db.delete(material)


def list_inbounds(db: Session, keyword: str | None = None, page: int = 1, page_size: int = 10):
    query = select(InboundRecord).options(selectinload(InboundRecord.material), selectinload(InboundRecord.supplier)).order_by(
        InboundRecord.id.desc()
    )
    if keyword:
        like = f"%{keyword.strip()}%"
        query = query.join(Material, Material.id == InboundRecord.material_id).where(
            InboundRecord.record_no.like(like) | Material.material_name.like(like)
        )
    total = db.execute(select(func.count()).select_from(query.subquery())).scalar_one()
    items = db.execute(query.offset((page - 1) * page_size).limit(page_size)).scalars().all()
    return total, [inbound_dict(item) for item in items]


def create_inbound(db: Session, payload, receiver_name: str):
    material = ensure_material_exists(db, payload.material_id)
    if payload.supplier_id and not db.get(Supplier, payload.supplier_id):
        raise HTTPException(status_code=200, detail="供应商不存在")
    record = InboundRecord(
        record_no=f"IN-{datetime.now().strftime('%Y%m%d%H%M%S')}-{material.id}",
        material_id=material.id,
        supplier_id=payload.supplier_id,
        batch_no=payload.batch_no,
        quantity=payload.quantity,
        unit_price=payload.unit_price,
        warehouse_location=payload.warehouse_location,
        receiver_name=payload.receiver_name or receiver_name,
        inbound_date=payload.inbound_date,
        remark=payload.remark,
    )
    material.stock_qty += payload.quantity
    db.add(record)
    db.flush()
    ensure_warnings(db)
    return inbound_dict(record)


def list_transfers(db: Session, current_user: User, keyword: str | None = None, page: int = 1, page_size: int = 10):
    query = select(TransferRequest).options(selectinload(TransferRequest.material)).order_by(TransferRequest.id.desc())
    if current_user.role in {"project", "recipient"}:
        query = query.where(TransferRequest.requested_by_id == current_user.id)
    if keyword:
        like = f"%{keyword.strip()}%"
        query = query.join(Material, Material.id == TransferRequest.material_id).where(
            TransferRequest.request_no.like(like) | TransferRequest.project_name.like(like) | Material.material_name.like(like)
        )
    total = db.execute(select(func.count()).select_from(query.subquery())).scalar_one()
    items = db.execute(query.offset((page - 1) * page_size).limit(page_size)).scalars().all()
    return total, [transfer_dict(item) for item in items]


def create_transfer(db: Session, payload, current_user: User):
    material = ensure_material_exists(db, payload.material_id)
    request = TransferRequest(
        request_no=f"TR-{datetime.now().strftime('%Y%m%d%H%M%S')}-{material.id}",
        project_name=payload.project_name,
        material_id=material.id,
        quantity=payload.quantity,
        requested_by_id=current_user.id,
        requested_by_name=current_user.display_name,
        recipient_name=payload.recipient_name,
        usage_scene=payload.usage_scene,
        reason=payload.reason,
        status="待审批",
    )
    db.add(request)
    db.flush()
    return transfer_dict(request)


def review_transfer(db: Session, request_id: int, payload, current_user: User):
    request = db.get(TransferRequest, request_id)
    if not request:
        raise HTTPException(status_code=200, detail="调拨申请不存在")
    if request.status not in {"待审批"}:
        raise HTTPException(status_code=200, detail="该申请已处理")
    material = ensure_material_exists(db, request.material_id)
    if payload.status == "已批准":
        if material.stock_qty < request.quantity:
            raise HTTPException(status_code=200, detail="库存不足，无法批准调拨")
        material.stock_qty -= request.quantity
        outbound = OutboundRecord(
            outbound_no=f"OUT-{datetime.now().strftime('%Y%m%d%H%M%S')}-{material.id}",
            transfer_request_id=request.id,
            material_id=material.id,
            quantity=request.quantity,
            recipient_user_id=request.requested_by_id,
            recipient_name=request.recipient_name,
            warehouse_admin_id=current_user.id,
            warehouse_admin_name=current_user.display_name,
            outbound_date=datetime.now(timezone.utc),
            status="待确认",
            remark=request.reason,
        )
        db.add(outbound)
        db.flush()
        request.status = "已批准"
        request.approved_by_id = current_user.id
        request.approved_by_name = current_user.display_name
        request.approved_at = datetime.now(timezone.utc)
        request.rejected_reason = None
        request.outbound_record_id = outbound.id
        ensure_warnings(db)
        return transfer_dict(request), outbound_dict(outbound)
    request.status = "已拒绝"
    request.approved_by_id = current_user.id
    request.approved_by_name = current_user.display_name
    request.approved_at = datetime.now(timezone.utc)
    request.rejected_reason = payload.rejected_reason or "未通过审批"
    return transfer_dict(request), None


def list_outbounds(db: Session, current_user: User, keyword: str | None = None, page: int = 1, page_size: int = 10):
    query = select(OutboundRecord).options(selectinload(OutboundRecord.material)).order_by(OutboundRecord.id.desc())
    if current_user.role == "recipient":
        query = query.where(OutboundRecord.recipient_user_id == current_user.id)
    if keyword:
        like = f"%{keyword.strip()}%"
        query = query.join(Material, Material.id == OutboundRecord.material_id).where(
            OutboundRecord.outbound_no.like(like) | Material.material_name.like(like)
        )
    total = db.execute(select(func.count()).select_from(query.subquery())).scalar_one()
    items = db.execute(query.offset((page - 1) * page_size).limit(page_size)).scalars().all()
    return total, [outbound_dict(item) for item in items]


def confirm_outbound(db: Session, outbound_id: int, current_user: User, remark: str | None = None):
    outbound = db.get(OutboundRecord, outbound_id)
    if not outbound:
        raise HTTPException(status_code=200, detail="出库记录不存在")
    if outbound.status == "已确认":
        raise HTTPException(status_code=200, detail="该出库记录已确认")
    outbound.status = "已确认"
    outbound.confirmed_at = datetime.now(timezone.utc)
    if remark:
        outbound.remark = remark
    transfer = db.get(TransferRequest, outbound.transfer_request_id)
    if transfer:
        transfer.status = "已完成"
    ensure_warnings(db)
    return outbound_dict(outbound)


def list_warnings(db: Session, keyword: str | None = None, page: int = 1, page_size: int = 10):
    ensure_warnings(db)
    query = select(StockWarning).options(selectinload(StockWarning.material)).order_by(StockWarning.id.desc())
    if keyword:
        like = f"%{keyword.strip()}%"
        query = query.join(Material, Material.id == StockWarning.material_id).where(
            Material.material_name.like(like) | Material.material_code.like(like)
        )
    total = db.execute(select(func.count()).select_from(query.subquery())).scalar_one()
    items = db.execute(query.offset((page - 1) * page_size).limit(page_size)).scalars().all()
    return total, [warning_dict(item) for item in items]


def list_checks(db: Session, keyword: str | None = None, page: int = 1, page_size: int = 10):
    query = select(InventoryCheck).order_by(InventoryCheck.id.desc())
    if keyword:
        like = f"%{keyword.strip()}%"
        query = query.where(InventoryCheck.check_no.like(like) | InventoryCheck.check_title.like(like))
    total = db.execute(select(func.count()).select_from(query.subquery())).scalar_one()
    items = db.execute(query.offset((page - 1) * page_size).limit(page_size)).scalars().all()
    return total, [check_dict(item) for item in items]


def create_check(db: Session, payload, current_user: User):
    check = InventoryCheck(
        check_no=f"IC-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        check_title=payload.check_title,
        check_scope=payload.check_scope,
        checked_by_id=current_user.id,
        checked_by_name=current_user.display_name,
        check_date=payload.check_date,
        status="已登记",
        remark=payload.remark,
    )
    db.add(check)
    db.flush()
    for item in payload.items:
        material = ensure_material_exists(db, item.material_id)
        diff = item.counted_qty - material.stock_qty
        if diff != 0:
            db.add(
                AdjustmentLog(
                    adjustment_no=f"ADJ-{datetime.now().strftime('%Y%m%d%H%M%S')}-{material.id}",
                    inventory_check_id=check.id,
                    material_id=material.id,
                    material_name=material.material_name,
                    expected_qty=material.stock_qty,
                    counted_qty=item.counted_qty,
                    difference_qty=diff,
                    status="待审核",
                    remark="盘点发现差异，等待审核",
                )
            )
    return check_dict(check)


def list_adjustments(db: Session, keyword: str | None = None, page: int = 1, page_size: int = 10):
    query = select(AdjustmentLog).order_by(AdjustmentLog.id.desc())
    if keyword:
        like = f"%{keyword.strip()}%"
        query = query.where(AdjustmentLog.adjustment_no.like(like) | AdjustmentLog.material_name.like(like))
    total = db.execute(select(func.count()).select_from(query.subquery())).scalar_one()
    items = db.execute(query.offset((page - 1) * page_size).limit(page_size)).scalars().all()
    return total, [adjustment_dict(item) for item in items]


def review_adjustment(db: Session, adjustment_id: int, payload, current_user: User):
    adjustment = db.get(AdjustmentLog, adjustment_id)
    if not adjustment:
        raise HTTPException(status_code=200, detail="调整记录不存在")
    if adjustment.status != "待审核":
        raise HTTPException(status_code=200, detail="该调整记录已处理")
    adjustment.status = payload.status
    adjustment.reviewed_by_id = current_user.id
    adjustment.reviewed_by_name = current_user.display_name
    adjustment.reviewed_at = datetime.now(timezone.utc)
    if payload.remark:
        adjustment.remark = payload.remark
    if payload.status == "已批准":
        material = ensure_material_exists(db, adjustment.material_id)
        material.stock_qty = adjustment.counted_qty
        ensure_warnings(db)
    return adjustment_dict(adjustment)

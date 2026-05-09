from app.models.catalog import Material, Supplier
from app.models.flow import AdjustmentLog, InboundRecord, InventoryCheck, OutboundRecord, StockWarning, TransferRequest
from app.models.user import User


def user_dict(user: User) -> dict:
    return {
        "id": user.id,
        "userName": user.user_name,
        "displayName": user.display_name,
        "role": user.role,
        "status": user.status,
        "phone": user.phone,
        "email": user.email,
        "lastLoginAt": user.last_login_at.isoformat() if user.last_login_at else None,
        "createdAt": user.created_at.isoformat() if user.created_at else None,
    }


def supplier_dict(item: Supplier) -> dict:
    return {
        "id": item.id,
        "name": item.name,
        "contactName": item.contact_name,
        "contactPhone": item.contact_phone,
        "address": item.address,
        "notes": item.notes,
        "createdAt": item.created_at.isoformat() if item.created_at else None,
    }


def material_dict(item: Material) -> dict:
    return {
        "id": item.id,
        "materialCode": item.material_code,
        "materialName": item.material_name,
        "category": item.category,
        "spec": item.spec,
        "unit": item.unit,
        "supplierId": item.supplier_id,
        "supplierName": item.supplier.name if item.supplier else None,
        "stockQty": int(item.stock_qty),
        "minStockQty": int(item.min_stock_qty),
        "location": item.location,
        "costPrice": float(item.cost_price) if item.cost_price is not None else None,
        "status": item.status,
        "createdAt": item.created_at.isoformat() if item.created_at else None,
    }


def inbound_dict(item: InboundRecord) -> dict:
    return {
        "id": item.id,
        "recordNo": item.record_no,
        "materialId": item.material_id,
        "materialName": item.material.material_name if item.material else None,
        "supplierId": item.supplier_id,
        "supplierName": item.supplier.name if item.supplier else None,
        "batchNo": item.batch_no,
        "quantity": item.quantity,
        "unitPrice": float(item.unit_price) if item.unit_price is not None else None,
        "warehouseLocation": item.warehouse_location,
        "receiverName": item.receiver_name,
        "inboundDate": item.inbound_date.isoformat() if item.inbound_date else None,
        "remark": item.remark,
        "createdAt": item.created_at.isoformat() if item.created_at else None,
    }


def transfer_dict(item: TransferRequest) -> dict:
    return {
        "id": item.id,
        "requestNo": item.request_no,
        "projectName": item.project_name,
        "materialId": item.material_id,
        "materialName": item.material.material_name if item.material else None,
        "quantity": item.quantity,
        "requestedById": item.requested_by_id,
        "requestedByName": item.requested_by_name,
        "recipientName": item.recipient_name,
        "usageScene": item.usage_scene,
        "reason": item.reason,
        "status": item.status,
        "approvedById": item.approved_by_id,
        "approvedByName": item.approved_by_name,
        "approvedAt": item.approved_at.isoformat() if item.approved_at else None,
        "rejectedReason": item.rejected_reason,
        "outboundRecordId": item.outbound_record_id,
        "createdAt": item.created_at.isoformat() if item.created_at else None,
    }


def outbound_dict(item: OutboundRecord) -> dict:
    return {
        "id": item.id,
        "outboundNo": item.outbound_no,
        "transferRequestId": item.transfer_request_id,
        "materialId": item.material_id,
        "materialName": item.material.material_name if item.material else None,
        "quantity": item.quantity,
        "recipientUserId": item.recipient_user_id,
        "recipientName": item.recipient_name,
        "warehouseAdminId": item.warehouse_admin_id,
        "warehouseAdminName": item.warehouse_admin_name,
        "outboundDate": item.outbound_date.isoformat() if item.outbound_date else None,
        "confirmedAt": item.confirmed_at.isoformat() if item.confirmed_at else None,
        "status": item.status,
        "remark": item.remark,
        "createdAt": item.created_at.isoformat() if item.created_at else None,
    }


def warning_dict(item: StockWarning) -> dict:
    return {
        "id": item.id,
        "materialId": item.material_id,
        "materialName": item.material.material_name if item.material else None,
        "warningLevel": item.warning_level,
        "currentQty": item.current_qty,
        "thresholdQty": item.threshold_qty,
        "status": item.status,
        "createdAt": item.created_at.isoformat() if item.created_at else None,
    }


def check_dict(item: InventoryCheck) -> dict:
    return {
        "id": item.id,
        "checkNo": item.check_no,
        "checkTitle": item.check_title,
        "checkScope": item.check_scope,
        "checkedById": item.checked_by_id,
        "checkedByName": item.checked_by_name,
        "checkDate": item.check_date.isoformat() if item.check_date else None,
        "status": item.status,
        "remark": item.remark,
        "createdAt": item.created_at.isoformat() if item.created_at else None,
    }


def adjustment_dict(item: AdjustmentLog) -> dict:
    return {
        "id": item.id,
        "adjustmentNo": item.adjustment_no,
        "inventoryCheckId": item.inventory_check_id,
        "materialId": item.material_id,
        "materialName": item.material_name,
        "expectedQty": item.expected_qty,
        "countedQty": item.counted_qty,
        "differenceQty": item.difference_qty,
        "status": item.status,
        "reviewedById": item.reviewed_by_id,
        "reviewedByName": item.reviewed_by_name,
        "reviewedAt": item.reviewed_at.isoformat() if item.reviewed_at else None,
        "remark": item.remark,
        "createdAt": item.created_at.isoformat() if item.created_at else None,
    }


from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.catalog import Material
from app.models.flow import AdjustmentLog, OutboundRecord, StockWarning, TransferRequest


def dashboard_stats(db: Session) -> dict:
    total_stock = db.execute(select(func.coalesce(func.sum(Material.stock_qty), 0))).scalar_one()
    low_stock_count = db.execute(
        select(func.count()).select_from(Material).where(Material.stock_qty <= Material.min_stock_qty)
    ).scalar_one()
    today_transfer_count = db.execute(
        select(func.count()).select_from(TransferRequest).where(func.date(TransferRequest.created_at) == func.date("now"))
    ).scalar_one()
    discrepancy_count = db.execute(
        select(func.count()).select_from(AdjustmentLog).where(AdjustmentLog.difference_qty != 0)
    ).scalar_one()

    top_materials = db.execute(
        select(Material.material_name, func.coalesce(func.sum(OutboundRecord.quantity), 0).label("qty"))
        .join(OutboundRecord, OutboundRecord.material_id == Material.id, isouter=True)
        .group_by(Material.id)
        .order_by(func.coalesce(func.sum(OutboundRecord.quantity), 0).desc(), Material.id.asc())
        .limit(5)
    ).all()

    return {
        "totalStock": int(total_stock or 0),
        "lowStockCount": int(low_stock_count or 0),
        "todayTransferCount": int(today_transfer_count or 0),
        "discrepancyCount": int(discrepancy_count or 0),
        "popularMaterials": [{"materialName": row[0], "quantity": int(row[1] or 0)} for row in top_materials],
    }


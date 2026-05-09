from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.response import ok
from app.db.session import get_db
from app.models.user import User
from app.schemas.entities import (
    AdjustmentReviewInput,
    InboundInput,
    InventoryCheckInput,
    OutboundConfirmInput,
    TransferInput,
    TransferReviewInput,
)
from app.services.common import page_result
from app.services.stock_service import (
    confirm_outbound,
    create_check,
    create_inbound,
    create_transfer,
    list_adjustments,
    list_checks,
    list_inbounds,
    list_outbounds,
    list_transfers,
    list_warnings,
    review_adjustment,
    review_transfer,
)

router = APIRouter(tags=["仓储业务"])


@router.get("/inbounds")
def inbounds(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, alias="pageSize", ge=1, le=100),
    keyword: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("warehouse")),
):
    total, items = list_inbounds(db, keyword, page, page_size)
    return ok(data=page_result(total, items, page, page_size))


@router.post("/inbounds")
def create_inbound_api(payload: InboundInput, db: Session = Depends(get_db), current_user: User = Depends(require_roles("warehouse"))):
    data = create_inbound(db, payload, current_user.display_name)
    db.commit()
    return ok(data=data, message="入库登记已保存")


@router.get("/transfers")
def transfers(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, alias="pageSize", ge=1, le=100),
    keyword: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    total, items = list_transfers(db, current_user, keyword, page, page_size)
    return ok(data=page_result(total, items, page, page_size))


@router.post("/transfers")
def create_transfer_api(payload: TransferInput, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    data = create_transfer(db, payload, current_user)
    db.commit()
    return ok(data=data, message="调拨申请已提交")


@router.put("/transfers/{request_id}/review")
def review_transfer_api(
    request_id: int,
    payload: TransferReviewInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("warehouse")),
):
    request, outbound = review_transfer(db, request_id, payload, current_user)
    db.commit()
    return ok(data={"request": request, "outbound": outbound}, message="调拨申请已处理")


@router.get("/outbounds")
def outbounds(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, alias="pageSize", ge=1, le=100),
    keyword: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    total, items = list_outbounds(db, current_user, keyword, page, page_size)
    return ok(data=page_result(total, items, page, page_size))


@router.put("/outbounds/{outbound_id}/confirm")
def confirm_outbound_api(
    outbound_id: int,
    payload: OutboundConfirmInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    data = confirm_outbound(db, outbound_id, current_user, payload.remark)
    db.commit()
    return ok(data=data, message="领用确认完成")


@router.get("/warnings")
def warnings(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, alias="pageSize", ge=1, le=100),
    keyword: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    total, items = list_warnings(db, keyword, page, page_size)
    db.commit()
    return ok(data=page_result(total, items, page, page_size))


@router.get("/checks")
def checks(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, alias="pageSize", ge=1, le=100),
    keyword: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("warehouse")),
):
    total, items = list_checks(db, keyword, page, page_size)
    return ok(data=page_result(total, items, page, page_size))


@router.post("/checks")
def create_check_api(payload: InventoryCheckInput, db: Session = Depends(get_db), current_user: User = Depends(require_roles("warehouse"))):
    data = create_check(db, payload, current_user)
    db.commit()
    return ok(data=data, message="盘点记录已生成")


@router.get("/adjustments")
def adjustments(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, alias="pageSize", ge=1, le=100),
    keyword: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("warehouse")),
):
    total, items = list_adjustments(db, keyword, page, page_size)
    return ok(data=page_result(total, items, page, page_size))


@router.put("/adjustments/{adjustment_id}/review")
def review_adjustment_api(
    adjustment_id: int,
    payload: AdjustmentReviewInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("warehouse")),
):
    data = review_adjustment(db, adjustment_id, payload, current_user)
    db.commit()
    return ok(data=data, message="调整记录已处理")


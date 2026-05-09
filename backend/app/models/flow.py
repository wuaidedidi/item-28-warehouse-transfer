from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class InboundRecord(Base, TimestampMixin):
    __tablename__ = "inbound_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    record_no: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id", ondelete="CASCADE"), nullable=False)
    supplier_id: Mapped[int | None] = mapped_column(ForeignKey("suppliers.id", ondelete="SET NULL"))
    batch_no: Mapped[str | None] = mapped_column(String(64))
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[float | None] = mapped_column(Numeric(10, 2))
    warehouse_location: Mapped[str | None] = mapped_column(String(128))
    receiver_name: Mapped[str] = mapped_column(String(64), nullable=False)
    inbound_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    remark: Mapped[str | None] = mapped_column(Text)

    material = relationship("Material")
    supplier = relationship("Supplier")


class TransferRequest(Base, TimestampMixin):
    __tablename__ = "transfer_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    request_no: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    project_name: Mapped[str] = mapped_column(String(128), nullable=False)
    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id", ondelete="CASCADE"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    requested_by_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    requested_by_name: Mapped[str] = mapped_column(String(64), nullable=False)
    recipient_name: Mapped[str] = mapped_column(String(64), nullable=False)
    usage_scene: Mapped[str] = mapped_column(String(128), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="待审批")
    approved_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    approved_by_name: Mapped[str | None] = mapped_column(String(64))
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    rejected_reason: Mapped[str | None] = mapped_column(Text)
    outbound_record_id: Mapped[int | None] = mapped_column(ForeignKey("outbound_records.id", ondelete="SET NULL"))

    material = relationship("Material")
    requester = relationship("User", foreign_keys=[requested_by_id])


class OutboundRecord(Base, TimestampMixin):
    __tablename__ = "outbound_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    outbound_no: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    transfer_request_id: Mapped[int] = mapped_column(
        ForeignKey("transfer_requests.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id", ondelete="CASCADE"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    recipient_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    recipient_name: Mapped[str] = mapped_column(String(64), nullable=False)
    warehouse_admin_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    warehouse_admin_name: Mapped[str] = mapped_column(String(64), nullable=False)
    outbound_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="待确认")
    remark: Mapped[str | None] = mapped_column(Text)

    material = relationship("Material")
    transfer_request = relationship("TransferRequest", foreign_keys=[transfer_request_id], post_update=True)
    recipient = relationship("User", foreign_keys=[recipient_user_id])


class StockWarning(Base, TimestampMixin):
    __tablename__ = "stock_warnings"
    __table_args__ = (UniqueConstraint("material_id", name="uq_warning_material"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id", ondelete="CASCADE"), nullable=False)
    warning_level: Mapped[str] = mapped_column(String(32), nullable=False, default="低库存")
    current_qty: Mapped[int] = mapped_column(Integer, nullable=False)
    threshold_qty: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="待处理")

    material = relationship("Material")


class InventoryCheck(Base, TimestampMixin):
    __tablename__ = "inventory_checks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    check_no: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    check_title: Mapped[str] = mapped_column(String(128), nullable=False)
    check_scope: Mapped[str] = mapped_column(String(128), nullable=False)
    checked_by_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    checked_by_name: Mapped[str] = mapped_column(String(64), nullable=False)
    check_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="已登记")
    remark: Mapped[str | None] = mapped_column(Text)


class AdjustmentLog(Base, TimestampMixin):
    __tablename__ = "adjustment_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    adjustment_no: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    inventory_check_id: Mapped[int] = mapped_column(ForeignKey("inventory_checks.id", ondelete="CASCADE"), nullable=False)
    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id", ondelete="CASCADE"), nullable=False)
    material_name: Mapped[str] = mapped_column(String(128), nullable=False)
    expected_qty: Mapped[int] = mapped_column(Integer, nullable=False)
    counted_qty: Mapped[int] = mapped_column(Integer, nullable=False)
    difference_qty: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="待审核")
    reviewed_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_by_name: Mapped[str | None] = mapped_column(String(64))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    remark: Mapped[str | None] = mapped_column(Text)

    inventory_check = relationship("InventoryCheck")
    material = relationship("Material")


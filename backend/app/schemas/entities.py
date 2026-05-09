from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class SupplierInput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(min_length=2, max_length=128)
    contact_name: str | None = Field(default=None, alias="contactName", max_length=64)
    contact_phone: str | None = Field(default=None, alias="contactPhone")
    address: str | None = Field(default=None, max_length=255)
    notes: str | None = None


class MaterialInput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    material_code: str = Field(alias="materialCode", min_length=2, max_length=64)
    material_name: str = Field(alias="materialName", min_length=2, max_length=128)
    category: str = Field(min_length=2, max_length=64)
    spec: str | None = Field(default=None, max_length=128)
    unit: str = Field(min_length=1, max_length=32)
    supplier_id: int | None = Field(default=None, alias="supplierId")
    stock_qty: int = Field(alias="stockQty", ge=0)
    min_stock_qty: int = Field(ge=0, alias="minStockQty")
    location: str | None = Field(default=None, max_length=128)
    cost_price: float | None = Field(default=None, alias="costPrice", ge=0)
    status: str = Field(default="启用", max_length=32)


class InboundInput(BaseModel):
    material_id: int = Field(alias="materialId")
    supplier_id: int | None = Field(default=None, alias="supplierId")
    batch_no: str | None = Field(default=None, alias="batchNo", max_length=64)
    quantity: int = Field(gt=0)
    unit_price: float | None = Field(default=None, alias="unitPrice", ge=0)
    warehouse_location: str | None = Field(default=None, alias="warehouseLocation", max_length=128)
    receiver_name: str = Field(alias="receiverName", min_length=2, max_length=64)
    inbound_date: datetime = Field(alias="inboundDate")
    remark: str | None = None


class TransferInput(BaseModel):
    project_name: str = Field(alias="projectName", min_length=2, max_length=128)
    material_id: int = Field(alias="materialId")
    quantity: int = Field(gt=0)
    recipient_name: str = Field(alias="recipientName", min_length=2, max_length=64)
    usage_scene: str = Field(alias="usageScene", min_length=2, max_length=128)
    reason: str | None = None


class TransferReviewInput(BaseModel):
    status: str = Field(min_length=2, max_length=32)
    rejected_reason: str | None = Field(default=None, alias="rejectedReason")


class OutboundConfirmInput(BaseModel):
    remark: str | None = None


class InventoryCheckItemInput(BaseModel):
    material_id: int = Field(alias="materialId")
    counted_qty: int = Field(alias="countedQty", ge=0)


class InventoryCheckInput(BaseModel):
    check_title: str = Field(alias="checkTitle", min_length=2, max_length=128)
    check_scope: str = Field(alias="checkScope", min_length=2, max_length=128)
    check_date: datetime = Field(alias="checkDate")
    remark: str | None = None
    items: list[InventoryCheckItemInput] = []


class AdjustmentReviewInput(BaseModel):
    status: str = Field(min_length=2, max_length=32)
    remark: str | None = None

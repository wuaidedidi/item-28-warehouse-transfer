from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.response import ok
from app.db.session import get_db
from app.schemas.entities import MaterialInput, SupplierInput
from app.services.common import page_result
from app.services.stock_service import (
    create_material,
    create_supplier,
    delete_material,
    delete_supplier,
    list_materials,
    list_suppliers,
    update_material,
    update_supplier,
)

router = APIRouter(tags=["物资与供应商"])


@router.get("/suppliers")
def suppliers(keyword: str | None = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return ok(data={"list": list_suppliers(db, keyword), "total": len(list_suppliers(db, keyword))})


@router.post("/suppliers")
def create_supplier_api(payload: SupplierInput, db: Session = Depends(get_db), current_user=Depends(require_roles("warehouse"))):
    data = create_supplier(db, payload)
    db.commit()
    return ok(data=data, message="供应商已创建")


@router.put("/suppliers/{supplier_id}")
def update_supplier_api(
    supplier_id: int,
    payload: SupplierInput,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("warehouse")),
):
    data = update_supplier(db, supplier_id, payload)
    db.commit()
    return ok(data=data, message="供应商已更新")


@router.delete("/suppliers/{supplier_id}")
def delete_supplier_api(supplier_id: int, db: Session = Depends(get_db), current_user=Depends(require_roles("warehouse"))):
    delete_supplier(db, supplier_id)
    db.commit()
    return ok(message="供应商已删除")


@router.get("/materials")
def materials(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, alias="pageSize", ge=1, le=100),
    keyword: str | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    total, items = list_materials(db, keyword, page, page_size)
    return ok(data=page_result(total, items, page, page_size))


@router.post("/materials")
def create_material_api(payload: MaterialInput, db: Session = Depends(get_db), current_user=Depends(require_roles("warehouse"))):
    data = create_material(db, payload)
    db.commit()
    return ok(data=data, message="物资已创建")


@router.put("/materials/{material_id}")
def update_material_api(
    material_id: int,
    payload: MaterialInput,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("warehouse")),
):
    data = update_material(db, material_id, payload)
    db.commit()
    return ok(data=data, message="物资已更新")


@router.delete("/materials/{material_id}")
def delete_material_api(material_id: int, db: Session = Depends(get_db), current_user=Depends(require_roles("warehouse"))):
    delete_material(db, material_id)
    db.commit()
    return ok(message="物资已删除")


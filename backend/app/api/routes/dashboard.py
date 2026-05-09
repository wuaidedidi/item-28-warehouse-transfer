from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.response import ok
from app.db.session import get_db
from app.services.dashboard_service import dashboard_stats

router = APIRouter(prefix="/dashboard", tags=["仓储看板"])


@router.get("/stats")
def stats(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return ok(data=dashboard_stats(db))


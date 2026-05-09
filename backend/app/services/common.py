from datetime import datetime, timezone
from math import ceil
from typing import Any

from sqlalchemy import Select, func
from sqlalchemy.orm import Session


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def paginate(query, page: int, page_size: int):
    total = query.session.execute(query.with_only_columns(func.count()).order_by(None)).scalar_one()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return total, items


def page_result(total: int, items: list[dict[str, Any]], page: int, page_size: int) -> dict[str, Any]:
    return {
        "total": total,
        "list": items,
        "page": page,
        "page_size": page_size,
        "page_count": ceil(total / page_size) if page_size else 0,
    }


def to_int(value):
    if value is None:
        return 0
    return int(value)


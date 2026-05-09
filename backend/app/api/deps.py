from collections.abc import Callable

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.response import fail
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


def get_current_user(token: str | None = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    from fastapi import HTTPException

    if not token:
        raise HTTPException(status_code=200, detail="登录已过期，请重新登录")
    try:
        payload = decode_access_token(token)
        user_id = int(payload.get("sub"))
    except Exception as exc:
        raise HTTPException(status_code=200, detail="登录已过期，请重新登录") from exc

    user = db.get(User, user_id)
    if not user or not user.status:
        raise HTTPException(status_code=200, detail="登录已过期，请重新登录")
    return user


def require_roles(*roles: str) -> Callable:
    def _dependency(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles and current_user.role != "admin":
            from fastapi import HTTPException

            raise HTTPException(status_code=200, detail="您没有权限访问该功能")
        return current_user

    return _dependency

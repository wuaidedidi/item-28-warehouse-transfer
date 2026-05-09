from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.services.formatters import user_dict


def login(db: Session, user_name: str, password: str) -> dict:
    user = db.execute(select(User).where(User.user_name == user_name)).scalar_one_or_none()
    if not user or not user.status:
        raise HTTPException(status_code=200, detail="用户名或密码错误")
    if not verify_password(password, user.password_hash):
        raise HTTPException(status_code=200, detail="用户名或密码错误")
    user.last_login_at = datetime.now(timezone.utc)
    token = create_access_token(user.id, user.user_name, user.role, user.display_name)
    return {"accessToken": token, "user": user_dict(user)}


def register(db: Session, user_name: str, display_name: str, password: str, phone: str | None, email: str | None) -> dict:
    if db.execute(select(User).where(User.user_name == user_name)).scalar_one_or_none():
        raise HTTPException(status_code=200, detail="用户名已存在")
    user = User(
        user_name=user_name,
        display_name=display_name,
        password_hash=hash_password(password),
        role="recipient",
        status=True,
        phone=phone,
        email=email,
    )
    db.add(user)
    db.flush()
    return user_dict(user)


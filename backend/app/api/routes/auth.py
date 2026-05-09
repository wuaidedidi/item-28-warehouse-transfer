from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.response import ok
from app.core.security import hash_password, verify_password
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import ChangePasswordRequest, LoginRequest, RegisterRequest, UpdateProfileRequest
from app.services.auth_service import login as login_service, register as register_service
from app.services.formatters import user_dict

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    data = login_service(db, payload.user_name, payload.password)
    db.commit()
    return ok(data=data, message="登录成功")


@router.post("/register")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    data = register_service(db, payload.user_name, payload.display_name, payload.password, payload.phone, payload.email)
    db.commit()
    return ok(data=data, message="注册成功")


@router.get("/me")
def me(current_user: User = Depends(get_current_user)):
    return ok(data=user_dict(current_user))


@router.put("/profile")
def update_profile(
    payload: UpdateProfileRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    current_user.display_name = payload.display_name
    current_user.phone = payload.phone
    current_user.email = payload.email
    db.commit()
    db.refresh(current_user)
    return ok(data=user_dict(current_user), message="个人资料已更新")


@router.put("/password")
def change_password(
    payload: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from fastapi import HTTPException

    if not verify_password(payload.old_password, current_user.password_hash):
        raise HTTPException(status_code=200, detail="原密码不正确")
    current_user.password_hash = hash_password(payload.new_password)
    db.commit()
    return ok(message="密码已更新")


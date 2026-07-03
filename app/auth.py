import time

from fastapi import Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session

from .config import ACCESS_EXPIRES, REFRESH_EXPIRES
from .database import get_db
from app.models.models import AdminUser, LoginLog, RefreshToken
from .security import (
    create_token,
    decode_token,
    has_permission,
    token_hash,
    verify_password,
)
from app.utils.utils import now_text


def actor_name(user: AdminUser) -> str:
    return user.name or user.email


def add_login_log(db: Session, request: Request, email: str, status: str):
    db.add(
        LoginLog(
            email=email,
            status=status,
            ip=request.client.host if request.client else "",
            userAgent=request.headers.get("user-agent", ""),
            createdAt=now_text(),
        )
    )


def get_current_user(authorization: str = Header(default=""), db: Session = Depends(get_db)) -> AdminUser:
    if not authorization.startswith("Bearer "):
        raise HTTPException(401, "not authenticated")
    payload = decode_token(authorization.removeprefix("Bearer ").strip())
    if not payload:
        raise HTTPException(401, "invalid token")
    user = db.get(AdminUser, int(payload.get("sub", 0)))
    if not user or user.status != "enabled":
        raise HTTPException(401, "account disabled or missing")
    return user


def require(permission: str):
    def guard(user: AdminUser = Depends(get_current_user)):
        permissions = list(user.role.permissions if user.role else [])
        if not has_permission(permissions, permission):
            raise HTTPException(403, "permission denied")
        return user

    return guard


def user_payload(user: AdminUser) -> dict:
    permissions = list(user.role.permissions if user.role else [])
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.roleCode,
        "roleCode": user.roleCode,
        "permissions": permissions,
    }


def create_session(db: Session, user: AdminUser):
    access = create_token({"sub": user.id, "type": "access"}, ACCESS_EXPIRES)
    refresh = create_token({"sub": user.id, "type": "refresh"}, REFRESH_EXPIRES)
    db.add(RefreshToken(userId=user.id, tokenHash=token_hash(refresh), expiresAt=int(time.time()) + REFRESH_EXPIRES, revoked=False))
    return {"user": user_payload(user), "accessToken": access, "refreshToken": refresh, "expiresIn": ACCESS_EXPIRES}

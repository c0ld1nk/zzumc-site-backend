import time

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session

from ..auth import (
    add_login_log,
    create_session,
    get_current_user,
    user_payload,
)
from ..database import get_db
from app.models.models import AdminUser, RefreshToken
from app.schemas.auth import LoginData, LoginRequest, RefreshRequest, UserOut
from app.schemas.common import ApiResponse
from ..security import decode_token, token_hash, verify_password
from app.utils.utils import now_text, ok

router = APIRouter()


@router.get("/health",response_model=ApiResponse[dict])
def health():
    return ok({"time": now_text()})


@router.get("/ready", response_model=ApiResponse[dict])
def ready():
    return ok({"ok": True})


@router.post("/api/v1/admin/auth/login", response_model=ApiResponse[LoginData])
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    password = payload.password
    user = db.query(AdminUser).filter(AdminUser.email == email).first()
    if not user or not verify_password(password, user.passwordHash) or user.status != "enabled":
        add_login_log(db, request, email, "failed")
        db.commit()
        raise HTTPException(401, "account or password is wrong")
    user.lastLoginAt = now_text()
    add_login_log(db, request, email, "success")
    data = create_session(db, user)
    db.commit()
    return ok(data)


@router.post("/api/v1/admin/auth/refresh", response_model=ApiResponse[LoginData])
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    refresh_token = payload.refreshToken
    decoded = decode_token(refresh_token)
    saved = db.query(RefreshToken).filter(RefreshToken.tokenHash == token_hash(refresh_token), RefreshToken.revoked == False).first()  # noqa: E712
    if not decoded or decoded.get("type") != "refresh" or not saved or saved.expiresAt < int(time.time()):
        raise HTTPException(401, "invalid refresh token")
    user = db.get(AdminUser, saved.userId)
    if not user or user.status != "enabled":
        raise HTTPException(401, "account disabled or missing")
    saved.revoked = True
    data = create_session(db, user)
    db.commit()
    return ok(data)


@router.post("/api/v1/admin/auth/logout")
def logout(payload: dict, db: Session = Depends(get_db)):
    refresh_token = str(payload.get("refreshToken", ""))
    if refresh_token:
        saved = db.query(RefreshToken).filter(RefreshToken.tokenHash == token_hash(refresh_token)).first()
        if saved:
            saved.revoked = True
            db.commit()
    return ok({"ok": True})


@router.get("/api/v1/admin/auth/me", response_model=ApiResponse[UserOut])
def me(user: AdminUser = Depends(get_current_user)):
    return ok(user_payload(user))

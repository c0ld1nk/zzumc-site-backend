from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth import require
from app.crud.crud import add_operation_log
from ..database import get_db
from app.models.models import AdminUser, Role
from app.schemas.common import ApiResponse
from app.schemas.role import RoleOut
from app.utils.utils import model_dict, ok

router = APIRouter(prefix="/api/v1/admin", tags=["permissions"])


@router.get("/roles", response_model=ApiResponse[list[RoleOut]])
def list_roles(db: Session = Depends(get_db), user: AdminUser = Depends(require("permissions:read"))):
    return ok([model_dict(row) for row in db.query(Role).order_by(Role.id).all()])


@router.get("/admin-users")
def list_admin_users(db: Session = Depends(get_db), user: AdminUser = Depends(require("permissions:read"))):
    roles = {role.code: role.name for role in db.query(Role).all()}
    users = []
    for row in db.query(AdminUser).order_by(AdminUser.id).all():
        data = model_dict(row)
        data["roleName"] = roles.get(row.roleCode, row.roleCode)
        users.append(data)
    return ok(users)


@router.patch("/admin-users/{row_id}/role")
def update_admin_role(row_id: int, payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("permissions:update-role"))):
    if row_id == user.id:
        return ok({"ok": False, "message": "current account cannot change own role"})
    target = db.get(AdminUser, row_id)
    role = db.query(Role).filter(Role.code == payload.get("roleCode")).first()
    if not target or not role:
        return ok({"ok": False, "message": "admin or role not found"})
    previous = target.roleCode
    target.roleCode = role.code
    add_operation_log(db, user, "permissions", "update-role", f"{target.email}: {previous} -> {role.code}")
    db.commit()
    data = model_dict(target)
    data["roleName"] = role.name
    return ok({"ok": True, "data": data})


@router.patch("/admin-users/{row_id}/status")
def update_admin_status(row_id: int, payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("permissions:update-status"))):
    if row_id == user.id:
        return ok({"ok": False, "message": "current account cannot disable itself"})
    target = db.get(AdminUser, row_id)
    if not target:
        return ok({"ok": False, "message": "admin not found"})
    target.status = str(payload.get("status") or ("disabled" if target.status == "enabled" else "enabled"))
    add_operation_log(db, user, "permissions", "toggle-status", f"{target.email}: {target.status}")
    db.commit()
    return ok({"ok": True, "data": model_dict(target)})

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth import require
from ..database import get_db
from app.models.models import AdminUser, LoginLog, OperationLog
from app.schemas.common import ApiResponse
from app.schemas.log import LoginLogOut, OperationLogOut
from app.utils.utils import model_dict, ok

router = APIRouter(prefix="/api/v1/admin/logs", tags=["logs"])


@router.get("/operations", response_model=ApiResponse[list[OperationLogOut]])
def list_operation_logs(db: Session = Depends(get_db), user: AdminUser = Depends(require("logs:read"))):
    return ok([model_dict(row) for row in db.query(OperationLog).order_by(OperationLog.id.desc()).all()])


@router.get("/logins", response_model=ApiResponse[list[LoginLogOut]])
def list_login_logs(db: Session = Depends(get_db), user: AdminUser = Depends(require("logs:read"))):
    return ok([model_dict(row) for row in db.query(LoginLog).order_by(LoginLog.id.desc()).all()])

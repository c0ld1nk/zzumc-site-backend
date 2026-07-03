from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import require
from app.crud.crud import ordered_delete, ordered_move, ordered_save
from ..database import get_db
from app.models.models import AdminUser, Resource
from app.schemas.common import ApiResponse, Page
from app.schemas.resource import ResourceOut
from app.utils.utils import model_dict, ok, page_or_list

router = APIRouter(prefix="/api/v1/admin/resources", tags=["resources"])


@router.get("", response_model=ApiResponse[Page[ResourceOut]])
def list_resources(page: int | None = None, pageSize: int | None = None, db: Session = Depends(get_db), user: AdminUser = Depends(require("resources:read"))):
    return ok(page_or_list(db.query(Resource).order_by(Resource.order, Resource.id).all(), page, pageSize))


@router.get("/{row_id}", response_model=ApiResponse[ResourceOut])
def get_resource(row_id: int, db: Session = Depends(get_db), user: AdminUser = Depends(require("resources:read"))):
    row = db.get(Resource, row_id)
    if not row:
        raise HTTPException(404, "not found")
    return ok(model_dict(row))


@router.post("", response_model=ApiResponse[ResourceOut])
def create_resource(payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("resources:create"))):
    return ok(model_dict(ordered_save(db, Resource, payload, "order", user, "resources")))


@router.put("/{row_id}", response_model=ApiResponse[ResourceOut])
def update_resource(row_id: int, payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("resources:update"))):
    payload["id"] = row_id
    return ok(model_dict(ordered_save(db, Resource, payload, "order", user, "resources")))


@router.delete("/{row_id}",response_model=ApiResponse[dict])
def remove_resource(row_id: int, db: Session = Depends(get_db), user: AdminUser = Depends(require("resources:delete"))):
    return ok(ordered_delete(db, Resource, row_id, "order", user, "resources"))


@router.post("/{row_id}/move", response_model=ApiResponse[ResourceOut])
def move_resource(row_id: int, payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("resources:update"))):
    return ok(model_dict(ordered_move(db, Resource, row_id, str(payload.get("action")), "order", user, "resources")))

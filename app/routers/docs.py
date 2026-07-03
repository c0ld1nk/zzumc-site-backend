from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import require
from app.crud.crud import ordered_delete, ordered_move, ordered_save
from ..database import get_db
from app.models.models import AdminUser, Doc
from app.schemas.common import ApiResponse, Page
from app.schemas.doc import DocOut
from app.utils.utils import model_dict, ok, page_or_list

router = APIRouter(prefix="/api/v1/admin/docs", tags=["docs"])


@router.get("", response_model=ApiResponse[Page[DocOut]])
def list_docs(page: int | None = None, pageSize: int | None = None, db: Session = Depends(get_db), user: AdminUser = Depends(require("docs:read"))):
    return ok(page_or_list(db.query(Doc).order_by(Doc.order, Doc.id).all(), page, pageSize))


@router.get("/{row_id}", response_model=ApiResponse[DocOut])
def get_doc(row_id: int, db: Session = Depends(get_db), user: AdminUser = Depends(require("docs:read"))):
    row = db.get(Doc, row_id)
    if not row:
        raise HTTPException(404, "not found")
    return ok(model_dict(row))


@router.post("", response_model=ApiResponse[DocOut])
def create_doc(payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("docs:create"))):
    return ok(model_dict(ordered_save(db, Doc, payload, "order", user, "docs")))


@router.put("/{row_id}", response_model=ApiResponse[DocOut])
def update_doc(row_id: int, payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("docs:update"))):
    payload["id"] = row_id
    return ok(model_dict(ordered_save(db, Doc, payload, "order", user, "docs")))


@router.delete("/{row_id}",response_model=ApiResponse[dict])
def remove_doc(row_id: int, db: Session = Depends(get_db), user: AdminUser = Depends(require("docs:delete"))):
    return ok(ordered_delete(db, Doc, row_id, "order", user, "docs"))


@router.post("/{row_id}/move", response_model=ApiResponse[DocOut])
def move_doc(row_id: int, payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("docs:update"))):
    return ok(model_dict(ordered_move(db, Doc, row_id, str(payload.get("action")), "order", user, "docs")))

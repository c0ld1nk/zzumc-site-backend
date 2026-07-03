from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import require
from app.crud.crud import delete_simple, save_simple
from ..database import get_db
from app.models.models import AdminUser, News
from app.utils.utils import model_dict, ok, page_or_list
from app.schemas.news import NewsBase, NewsCreate, NewsUpdate
from app.schemas.common import ApiResponse,Page

router = APIRouter(prefix="/api/v1/admin/news", tags=["news"])


@router.get("",response_model=ApiResponse[Page[NewsBase]])
def list_news(page: int | None = None, pageSize: int | None = None, db: Session = Depends(get_db), user: AdminUser = Depends(require("news:read"))):
    return ok(page_or_list(db.query(News).order_by(News.id.desc()).all(), page, pageSize))


@router.get("/{row_id}",response_model=ApiResponse[NewsBase])
def get_news(row_id: int, db: Session = Depends(get_db), user: AdminUser = Depends(require("news:read"))):
    row = db.get(News, row_id)
    if not row:
        raise HTTPException(404, "not found")
    return ok(model_dict(row))


@router.post("",response_model=ApiResponse[NewsCreate])
def create_news(payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("news:create"))):
    if isinstance(payload.get("tags"), str):
        payload["tags"] = [item.strip() for item in payload["tags"].split(",") if item.strip()]
    return ok(model_dict(save_simple(db, News, payload, user, "news")))


@router.put("/{row_id}",response_model=ApiResponse[NewsUpdate])
def update_news(row_id: int, payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("news:update"))):
    payload["id"] = row_id
    if isinstance(payload.get("tags"), str):
        payload["tags"] = [item.strip() for item in payload["tags"].split(",") if item.strip()]
    return ok(model_dict(save_simple(db, News, payload, user, "news")))


@router.delete("/{row_id}",response_model=ApiResponse[dict])
def remove_news(row_id: int, db: Session = Depends(get_db), user: AdminUser = Depends(require("news:delete"))):
    return ok(delete_simple(db, News, row_id, user, "news"))

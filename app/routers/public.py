from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from app.models.models import Doc, News, Resource, Server
from app.schemas.common import ApiResponse
from app.schemas.doc import DocOut
from app.schemas.news import NewsBase
from app.schemas.resource import ResourceOut
from app.schemas.server import ServerOut
from app.utils.utils import model_dict, ok

router = APIRouter(prefix="/api/v1/public", tags=["public"])


@router.get("/news", response_model=ApiResponse[list[NewsBase]])
def public_news(db: Session = Depends(get_db)):
    return ok([model_dict(row) for row in db.query(News).filter(News.status == "published").order_by(News.pinned.desc(), News.id.desc()).all()])


@router.get("/news/{slug}", response_model=ApiResponse[NewsBase])
def public_news_detail(slug: str, db: Session = Depends(get_db)):
    row = db.query(News).filter(News.slug == slug, News.status == "published").first()
    if not row:
        raise HTTPException(404, "not found")
    return ok(model_dict(row))


@router.get("/docs", response_model=ApiResponse[list[DocOut]])
def public_docs(db: Session = Depends(get_db)):
    return ok([model_dict(row) for row in db.query(Doc).filter(Doc.status == "published").order_by(Doc.order, Doc.id).all()])


@router.get("/docs/{slug}", response_model=ApiResponse[DocOut])
def public_doc_detail(slug: str, db: Session = Depends(get_db)):
    row = db.query(Doc).filter(Doc.slug == slug, Doc.status == "published").first()
    if not row:
        raise HTTPException(404, "not found")
    return ok(model_dict(row))


@router.get("/resources", response_model=ApiResponse[list[ResourceOut]])
def public_resources(db: Session = Depends(get_db)):
    return ok([model_dict(row) for row in db.query(Resource).filter(Resource.status == "enabled").order_by(Resource.order, Resource.id).all()])


@router.get("/servers", response_model=ApiResponse[list[ServerOut]])
def public_servers(db: Session = Depends(get_db)):
    return ok([model_dict(row) for row in db.query(Server).order_by(Server.weight, Server.id).all()])

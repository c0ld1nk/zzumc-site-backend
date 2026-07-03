from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from mcstatus import JavaServer
from ..auth import require
from app.crud.crud import add_operation_log, ordered_delete, ordered_save
from ..database import get_db
from app.models.models import AdminUser, Server
from app.schemas.common import ApiResponse
from app.schemas.server import ServerOut
from app.utils.utils import model_dict, now_text, ok

router = APIRouter(prefix="/api/v1/admin/servers", tags=["servers"])


def sync_server_row(row: Server):
    try:
        server = JavaServer.lookup(f"{row.host}:{row.port}")
        status = server.status()
        row.status = "online"
        row.currentPlayers = status.players.online
        row.maxPlayers = status.players.max
        row.latency = status.latency
    except Exception as e:
        row.status = "offline"
        row.playersOnline = 0
        row.playersMax = 0
        row.latency = 0
    row.updatedAt = now_text()


@router.get("", response_model=ApiResponse[list[ServerOut]])
def list_servers(db: Session = Depends(get_db), user: AdminUser = Depends(require("servers:read"))):
    return ok([model_dict(row) for row in db.query(Server).order_by(Server.weight, Server.id).all()])


@router.get("/{row_id}", response_model=ApiResponse[ServerOut])
def get_server(row_id: int, db: Session = Depends(get_db), user: AdminUser = Depends(require("servers:read"))):
    row = db.get(Server, row_id)
    if not row:
        raise HTTPException(404, "not found")
    return ok(model_dict(row))


@router.post("", response_model=ApiResponse[ServerOut])
def create_server(payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("servers:create"))):
    return ok(model_dict(ordered_save(db, Server, payload, "weight", user, "servers")))


@router.put("/{row_id}", response_model=ApiResponse[ServerOut])
def update_server(row_id: int, payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("servers:update"))):
    payload["id"] = row_id
    return ok(model_dict(ordered_save(db, Server, payload, "weight", user, "servers")))


@router.delete("/{row_id}",response_model=ApiResponse[dict])
def remove_server(row_id: int, db: Session = Depends(get_db), user: AdminUser = Depends(require("servers:delete"))):
    return ok(ordered_delete(db, Server, row_id, "weight", user, "servers"))


@router.post("/{row_id}/sync")
def sync_server(row_id: int, db: Session = Depends(get_db), user: AdminUser = Depends(require("servers:sync"))):
    row = db.get(Server, row_id)
    if not row:
        raise HTTPException(404, "not found")
    sync_server_row(row)
    add_operation_log(db, user, "servers", "sync", row.name)
    db.commit()
    return ok({"ok": True, "data": model_dict(row)})


@router.post("/sync-all")
def sync_servers(db: Session = Depends(get_db), user: AdminUser = Depends(require("servers:sync"))):
    rows = db.query(Server).all()
    for row in rows:
        sync_server_row(row)
    add_operation_log(db, user, "servers", "sync-all", f"{len(rows)} servers")
    db.commit()
    return ok({"ok": True})

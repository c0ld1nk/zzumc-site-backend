from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import require
from app.crud.crud import add_operation_log
from ..database import get_db
from app.models.models import AdminUser, Player, PlayerSyncLog
from app.schemas.common import ApiResponse
from app.schemas.log import PlayerSyncLogOut
from app.schemas.player import PlayerOut
from app.utils.utils import model_dict, now_text, ok

router = APIRouter(prefix="/api/v1/admin/players", tags=["players"])


@router.get("", response_model=ApiResponse[list[PlayerOut]])
def list_players(db: Session = Depends(get_db), user: AdminUser = Depends(require("players:read"))):
    return ok([model_dict(row) for row in db.query(Player).order_by(Player.username).all()])


@router.patch("/{row_id}")
def update_player(row_id: int, payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("players:update"))):
    row = db.get(Player, row_id)
    if not row:
        raise HTTPException(404, "not found")
    for key, value in payload.items():
        if hasattr(row, key):
            setattr(row, key, value)
    row.updatedAt = now_text()
    add_operation_log(db, user, "players", "update", row.username)
    db.commit()
    return ok({"ok": True, "data": model_dict(row)})


@router.post("/sync")
def sync_players(db: Session = Depends(get_db), user: AdminUser = Depends(require("players:sync"))):
    rows = db.query(Player).order_by(Player.id).all()
    for row in rows[:2]:
        row.lastSeenAt = now_text()
        row.updatedAt = now_text()
    created_count = 0
    if len(rows) < 20:
        next_id = (max([row.id for row in rows]) if rows else 0) + 1
        db.add(Player(uuid=f"mock-{next_id}", username=f"NewPlayer{next_id}", nickname=f"NewPlayer{next_id}", skinSiteId=f"skin_{1000 + next_id}", group="Unassigned", status="active", lastSeenAt=now_text(), updatedAt=now_text()))
        created_count = 1
    log = PlayerSyncLog(source="skin-site", status="success", total=len(rows) + created_count, created=created_count, updated=min(2, len(rows)), message="sync completed", createdAt=now_text())
    db.add(log)
    add_operation_log(db, user, "players", "sync", "skin-site")
    db.commit()
    return ok({"ok": True, "message": "sync completed", "createdCount": created_count, "updatedCount": min(2, len(rows)), "total": len(rows) + created_count})


@router.get("/sync-logs", response_model=ApiResponse[list[PlayerSyncLogOut]])
def player_sync_logs(db: Session = Depends(get_db), user: AdminUser = Depends(require("players:read"))):
    return ok([model_dict(row) for row in db.query(PlayerSyncLog).order_by(PlayerSyncLog.id.desc()).all()])

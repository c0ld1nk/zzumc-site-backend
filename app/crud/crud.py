from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.models import OperationLog
from app.utils.utils import now_text


def actor_name(user) -> str:
    return user.name or user.email


def add_operation_log(db: Session, user, module: str, action: str, target: str, result: str = "success"):
    db.add(
        OperationLog(
            actor=actor_name(user),
            module=module,
            action=action,
            target=target,
            result=result,
            createdAt=now_text(),
        )
    )


def save_simple(db: Session, model, payload: dict, user, module: str):
    row_id = payload.get("id")
    row = db.get(model, int(row_id)) if row_id else model()
    if not row:
        raise HTTPException(404, "not found")
    for key, value in payload.items():
        if key in {"id", "insertFirst"}:
            continue
        if hasattr(row, key):
            setattr(row, key, value)
    if hasattr(row, "updatedAt"):
        row.updatedAt = now_text()
    db.add(row)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "duplicate value")
    add_operation_log(db, user, module, "update" if row_id else "create", getattr(row, "title", getattr(row, "name", f"id:{row.id}")))
    db.commit()
    db.refresh(row)
    return row


def delete_simple(db: Session, model, row_id: int, user, module: str):
    row = db.get(model, row_id)
    if not row:
        raise HTTPException(404, "not found")
    target = getattr(row, "title", getattr(row, "name", f"id:{row_id}"))
    db.delete(row)
    add_operation_log(db, user, module, "delete", target)
    db.commit()
    return {"ok": True}


def ordered_save(db: Session, model, payload: dict, order_field: str, user, module: str):
    rows = db.query(model).order_by(getattr(model, order_field), model.id).all()
    row_id = payload.get("id")
    row = db.get(model, int(row_id)) if row_id else model()
    if row_id and not row:
        raise HTTPException(404, "not found")
    for key, value in payload.items():
        if key in {"id", "insertFirst"}:
            continue
        if hasattr(row, key):
            setattr(row, key, value)
    row.updatedAt = now_text()
    if not row_id:
        db.add(row)
        db.flush()
    others = [item for item in rows if item.id != row.id]
    desired = 1 if payload.get("insertFirst") else int(payload.get(order_field) or getattr(row, order_field) or len(others) + 1)
    desired = max(1, min(desired, len(others) + 1))
    others.insert(desired - 1, row)
    for index, item in enumerate(others, start=1):
        setattr(item, order_field, index)
    add_operation_log(db, user, module, "update" if row_id else "create", getattr(row, "title", getattr(row, "name", f"id:{row.id}")))
    db.commit()
    db.refresh(row)
    return row


def ordered_delete(db: Session, model, row_id: int, order_field: str, user, module: str):
    row = db.get(model, row_id)
    if not row:
        raise HTTPException(404, "not found")
    target = getattr(row, "title", getattr(row, "name", f"id:{row_id}"))
    db.delete(row)
    db.flush()
    rows = db.query(model).order_by(getattr(model, order_field), model.id).all()
    for index, item in enumerate(rows, start=1):
        setattr(item, order_field, index)
    add_operation_log(db, user, module, "delete", target)
    db.commit()
    return {"ok": True}


def ordered_move(db: Session, model, row_id: int, action: str, order_field: str, user, module: str):
    rows = db.query(model).order_by(getattr(model, order_field), model.id).all()
    index = next((i for i, item in enumerate(rows) if item.id == row_id), -1)
    if index < 0:
        raise HTTPException(404, "not found")
    if action == "up" and index > 0:
        rows[index - 1], rows[index] = rows[index], rows[index - 1]
    elif action == "down" and index < len(rows) - 1:
        rows[index + 1], rows[index] = rows[index], rows[index + 1]
    elif action == "top" and index > 0:
        rows.insert(0, rows.pop(index))
    elif action == "bottom" and index < len(rows) - 1:
        rows.append(rows.pop(index))
    for idx, item in enumerate(rows, start=1):
        setattr(item, order_field, idx)
        item.updatedAt = now_text()
    row = next(item for item in rows if item.id == row_id)
    add_operation_log(db, user, module, "move", getattr(row, "title", f"id:{row.id}"))
    db.commit()
    db.refresh(row)
    return row


def singleton(db: Session, model):
    row = db.get(model, 1)
    if row:
        return row
    row = model(id=1, updatedAt=now_text())
    db.add(row)
    db.commit()
    return row


def save_setting(db: Session, model, payload: dict, user, action: str, target: str):
    row = singleton(db, model)
    for key, value in payload.items():
        if key != "id" and hasattr(row, key):
            setattr(row, key, value)
    if hasattr(row, "requestTimeoutMs"):
        row.requestTimeoutMs = max(1000, min(60000, int(row.requestTimeoutMs or 5000)))
    row.updatedAt = now_text()
    add_operation_log(db, user, "settings", action, target)
    db.commit()
    return row

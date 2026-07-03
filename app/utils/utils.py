from datetime import datetime
from typing import Any


def now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def ok(data: Any = None):
    return {"code": 0, "message": "ok", "data": data}


def model_dict(row) -> dict:
    data = {column.name: getattr(row, column.name) for column in row.__table__.columns}
    data.pop("passwordHash", None)
    data.pop("tokenHash", None)
    return data


def page_or_list(rows, page: int = 1, pageSize: int = 20):
    data = [model_dict(row) for row in rows]
    start = max(page - 1, 0) * pageSize
    return {"list": data[start: start + pageSize], "total": len(data), "page": page, "pageSize": pageSize}

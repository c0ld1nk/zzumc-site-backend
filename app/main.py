from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .database import Base, engine, get_db
from .seed import seed_db
from .routers import auth, docs, logs, news, permissions, players, public, resources, servers, settings

app = FastAPI(title="ZZUMC Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_error(_, exc: HTTPException):
    detail = exc.detail if isinstance(exc.detail, str) else "request failed"
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.status_code, "message": detail, "data": None},
    )


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    db = next(get_db())
    try:
        seed_db(db)
    finally:
        db.close()


app.include_router(auth.router)
app.include_router(news.router)
app.include_router(docs.router)
app.include_router(resources.router)
app.include_router(servers.router)
app.include_router(players.router)
app.include_router(permissions.router)
app.include_router(logs.router)
app.include_router(settings.router)
app.include_router(public.router)

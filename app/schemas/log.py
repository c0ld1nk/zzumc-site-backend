from .common import ORMModel


class OperationLogOut(ORMModel):
    id: int
    actor: str
    module: str
    action: str
    target: str
    result: str
    createdAt: str


class LoginLogOut(ORMModel):
    id: int
    email: str
    status: str
    ip: str
    createdAt: str
    userAgent: str


class PlayerSyncLogOut(ORMModel):
    id: int
    source: str
    status: str
    total: int
    created: int
    updated: int
    message: str
    createdAt: str
from .common import ORMModel


class RoleOut(ORMModel):
    id: int
    code: str
    name: str
    permissions: list
    description: str
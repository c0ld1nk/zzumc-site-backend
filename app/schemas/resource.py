from .common import ORMModel


class ResourceOut(ORMModel):
    id: int
    title: str
    type: str
    summary: str
    url: str
    provider: str
    status: str
    order: int
    updatedAt: str
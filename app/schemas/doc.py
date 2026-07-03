from .common import ORMModel


class DocOut(ORMModel):
    id: int
    title: str
    group: str
    order: int
    status: str
    author: str
    updatedAt: str
    slug: str
    description: str
    content: str
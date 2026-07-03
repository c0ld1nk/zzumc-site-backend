from .common import ORMModel


class NewsBase(ORMModel):
    title: str
    category: str = ""
    tags: list = []
    author: str = ""
    status: str = "draft"
    featured: bool = False
    pinned: bool = False
    publishedAt: str = ""
    updatedAt: str = ""
    slug: str
    summary: str = ""
    content: str = ""


class NewsCreate(NewsBase):
    pass


class NewsUpdate(NewsBase):
    pass


class NewsOut(NewsBase):
    id: int
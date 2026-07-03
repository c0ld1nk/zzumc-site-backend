from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class Page(BaseModel, Generic[T]):
    list: list[T]
    total: int
    page: int
    pageSize: int

class ApiResponse(BaseModel, Generic[T]):
    code: int
    message: str
    data: T | None = None
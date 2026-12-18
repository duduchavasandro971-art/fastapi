
from pydantic import BaseModel, ConfigDict


class BookModel(BaseModel):
    id: int
    title: str
    author: str
    pages: int
    is_available: bool

    model_config = ConfigDict(from_attributes=True)


class BookListResponse(BaseModel):
    books: list[BookModel]

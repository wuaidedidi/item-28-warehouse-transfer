from pydantic import BaseModel, Field


class PageQuery(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1, le=100)
    keyword: str | None = None


class PageResponse(BaseModel):
    total: int
    list: list
    page: int
    page_size: int


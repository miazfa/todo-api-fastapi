from pydantic import BaseModel, field_validator
from typing import Literal


class TodoCreate(BaseModel):
    title: str
    description: str | None = None

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("El título no puede estar vacío")
        return v.strip()


class TodoUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: Literal["pending", "done"] | None = None

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v: str | None) -> str | None:
        if v is not None and not v.strip():
            raise ValueError("El título no puede estar vacío")
        return v.strip() if v else v


class TodoResponse(BaseModel):
    id: int
    title: str
    description: str | None
    status: str

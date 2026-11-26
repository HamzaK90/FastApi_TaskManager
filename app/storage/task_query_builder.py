from typing import Literal, Self

from sqlalchemy import ColumnElement, Select, func, or_, select
from sqlalchemy.orm import selectinload

from app.models.tag import Tag
from app.models.task import Task


class TaskQueryBuilder:
    def __init__(self) -> None:
        self._conditions: list[ColumnElement[bool]] = []
        self._limit: int | None = None
        self._offset = 0

    def with_status(self, status: Literal["pending", "completed"] | None) -> Self:
        if status is not None:
            self._conditions.append(Task.completed == (status == "completed"))
        return self

    def with_tag(self, tag: str | None) -> Self:
        if tag is not None:
            self._conditions.append(Task.tags.any(Tag.name == tag))
        return self

    def with_search(self, search: str | None) -> Self:
        if search is not None:
            self._conditions.append(
                or_(
                    Task.title.icontains(search, autoescape=True),
                    Task.description.icontains(search, autoescape=True),
                )
            )
        return self

    def paginate(self, limit: int, offset: int) -> Self:
        self._limit = limit
        self._offset = offset
        return self

    def build(self) -> Select[tuple[Task]]:
        query = (
            select(Task)
            .where(*self._conditions)
            .options(selectinload(Task.tags))
            .order_by(Task.id)
        )
        if self._limit is not None:
            query = query.limit(self._limit).offset(self._offset)
        return query

    def build_count(self) -> Select[tuple[int]]:
        return select(func.count()).select_from(Task).where(*self._conditions)
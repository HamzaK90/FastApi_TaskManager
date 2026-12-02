from sqlalchemy import Select
from sqlalchemy.orm import selectinload

from app.models.task import Task
from app.storage.base_storage import Storage
from app.storage.task_query_builder import TaskSummaryRow


class TaskStorage(Storage[Task]):
    model = Task

    async def add(self, obj: Task) -> Task:
        await super().add(obj)
        await self._session.refresh(obj, ["created_at"])
        return obj

    async def get(self, obj_id: int) -> Task | None:
        return await self._session.get(Task, obj_id, options=[selectinload(Task.tags)])

    async def find(self, query: Select[tuple[int, str, str]]) -> list[TaskSummaryRow]:
        return list((await self._session.execute(query)).all())

    async def count(self, query: Select[tuple[int]]) -> int:
        return await self._session.scalar(query) or 0

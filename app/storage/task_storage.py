from sqlalchemy import Select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.task import Task


class TaskStorage:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, task: Task) -> Task:
        self._session.add(task)
        await self._session.commit()
        return task

    async def get(self, task_id: int) -> Task | None:
        return await self._session.get(Task, task_id, options=[selectinload(Task.tags)])

    async def find(self, query: Select[tuple[Task]]) -> list[Task]:
        return list(await self._session.scalars(query))

    async def count(self, query: Select[tuple[int]]) -> int:
        return await self._session.scalar(query) or 0
    
    async def save(self, task: Task) -> Task:
        await self._session.commit()
        return task

    async def delete(self, task: Task) -> None:
        await self._session.delete(task)
        await self._session.commit()
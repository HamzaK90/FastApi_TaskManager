from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.task_service import TaskService
from app.storage.task_storage import TaskStorage
from app.storage.user_storage import UserStorage
from app.storage.tag_storage import TagStorage


def get_task_service(db: Annotated[AsyncSession, Depends(get_db)]) -> TaskService:
    return TaskService(TaskStorage(db), UserStorage(db), TagStorage(db))


TaskServiceDep = Annotated[TaskService, Depends(get_task_service)]

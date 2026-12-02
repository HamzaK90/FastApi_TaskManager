from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.task import Task
from app.models.user import User
from app.storage.base_storage import Storage


class UserStorage(Storage[User]):
    model = User

    async def get_by_email(self, email: str) -> User | None:
        return await self._session.scalar(select(User).where(User.email == email))

    async def get_with_tasks(self, user_id: int) -> User | None:
        query = (
            select(User)
            .where(User.id == user_id)
            .options(selectinload(User.tasks).selectinload(Task.tags))
        )
        return await self._session.scalar(query)

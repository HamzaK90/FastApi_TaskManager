from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Base


class Storage[ModelT: Base]:
    model: type[ModelT]

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, obj: ModelT) -> ModelT:
        self._session.add(obj)
        await self._session.commit()
        return obj

    async def get(self, obj_id: int) -> ModelT | None:
        return await self._session.get(self.model, obj_id)

    async def save(self, obj: ModelT) -> ModelT:
        await self._session.commit()
        return obj

    async def delete(self, obj: ModelT) -> None:
        await self._session.delete(obj)
        await self._session.commit()

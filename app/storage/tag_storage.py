from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tag import Tag


class TagStorage:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_or_build(self, names: list[str]) -> list[Tag]:
        unique_names = list(dict.fromkeys(names))
        if not unique_names:
            return []
        result = await self._session.scalars(select(Tag).where(Tag.name.in_(unique_names)))
        existing = {tag.name: tag for tag in result}
        return [existing.get(name) or Tag(name=name) for name in unique_names]
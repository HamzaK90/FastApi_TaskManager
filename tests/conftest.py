from collections.abc import AsyncIterator, Iterator

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import NullPool, create_engine, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings
from app.database import get_db
from app.main import app

test_engine = create_async_engine(settings.test_database_url, poolclass=NullPool)
TestSessionLocal = async_sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)
cleanup_engine = create_engine(settings.test_database_url.replace("+aiomysql", "+pymysql"))

@pytest.fixture(scope="session", autouse=True)
def migrated_database() -> Iterator[None]:
    alembic_config = Config("alembic.ini")
    alembic_config.attributes["database_url"] = settings.test_database_url
    command.upgrade(alembic_config, "head")
    yield
    command.downgrade(alembic_config, "base")


@pytest.fixture
def client() -> Iterator[TestClient]:
    async def get_test_db() -> AsyncIterator[AsyncSession]:
        async with TestSessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = get_test_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

    with cleanup_engine.begin() as connection:
        connection.execute(text("delete from task_tags"))
        connection.execute(text("delete from tasks"))
        connection.execute(text("delete from tags"))
        connection.execute(text("delete from users"))


@pytest.fixture
def user_id(client: TestClient) -> int:
    response = client.post("/users", json={"name": "Sara Haddad", "email": "sara@example.com"})
    assert response.status_code == 201
    return response.json()["id"]

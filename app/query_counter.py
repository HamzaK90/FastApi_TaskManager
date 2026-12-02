import logging
from collections.abc import Awaitable, Callable
from contextvars import ContextVar

from fastapi import Request, Response
from sqlalchemy import event
from sqlalchemy.engine import Engine

logger = logging.getLogger("app.queries")


class QueryCounter:
    def __init__(self) -> None:
        self.count = 0


current_counter: ContextVar[QueryCounter | None] = ContextVar("current_counter", default=None)


@event.listens_for(Engine, "before_cursor_execute")
def count_query(*args: object) -> None:
    counter = current_counter.get()
    if counter is not None:
        counter.count += 1


async def log_query_count(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    counter = QueryCounter()
    token = current_counter.set(counter)
    try:
        response = await call_next(request)
    finally:
        current_counter.reset(token)
    response.headers["X-Query-Count"] = str(counter.count)
    logger.info("%s %s -> %d queries", request.method, request.url.path, counter.count)
    return response

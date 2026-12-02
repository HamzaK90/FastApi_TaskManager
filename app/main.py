from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions import AppError
from app.routers.users import router as users_router
from app.routers.routes import router as tasks_router
from app.logging_config import setup_logging
from app.query_counter import log_query_count

setup_logging()

app = FastAPI(
    title="Task Management API",
    description="A RESTful API for managing to-do tasks.",
    version="1.0.0",
)

app.middleware("http")(log_query_count)
app.include_router(tasks_router)
app.include_router(users_router)


@app.exception_handler(AppError)
def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": str(exc)})

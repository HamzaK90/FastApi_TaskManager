from typing import Annotated

from fastapi import APIRouter, Query, status


from app.dependencies.task_dependencies import TaskServiceDep
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskFilters, TaskResponse, TaskUpdate, TaskPage
from app.schemas.tag import TagsAdd


router = APIRouter(prefix="/tasks", tags=["Tasks"])

TASK_NOT_FOUND = {status.HTTP_404_NOT_FOUND: {"description": "Task not found"}}


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(data: TaskCreate, service: TaskServiceDep) -> Task:
    return await service.create_task(data)


@router.get("", response_model=TaskPage)
async def list_tasks(filters: Annotated[TaskFilters, Query()], service: TaskServiceDep) -> dict[str, object]:
    tasks, total = await service.list_tasks(filters)
    return {"items": tasks, "total": total, "limit": filters.limit, "offset": filters.offset}

@router.get("/{task_id}", response_model=TaskResponse, responses=TASK_NOT_FOUND)
async def get_task(task_id: int, service: TaskServiceDep) -> Task:
    return await service.get_task(task_id)


@router.patch("/{task_id}", response_model=TaskResponse, responses=TASK_NOT_FOUND)
async def update_task(task_id: int, data: TaskUpdate, service: TaskServiceDep) -> Task:
    return await service.update_task(task_id, data)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT, responses=TASK_NOT_FOUND)
async def delete_task(task_id: int, service: TaskServiceDep) -> None:
    await service.delete_task(task_id)


@router.post("/{task_id}/tags", response_model=TaskResponse, responses=TASK_NOT_FOUND)
async def add_tags(task_id: int, data: TagsAdd, service: TaskServiceDep) -> Task:
    return await service.add_tags(task_id, data)

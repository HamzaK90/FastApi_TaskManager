from app.exceptions import TaskNotFoundError, UserNotFoundError
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskFilters, TaskUpdate
from app.storage.task_storage import TaskStorage
from app.storage.user_storage import UserStorage
from app.schemas.tag import TagsAdd
from app.storage.tag_storage import TagStorage
from app.storage.task_query_builder import TaskQueryBuilder, TaskSummaryRow


class TaskService:
    def __init__(self, storage: TaskStorage, user_storage: UserStorage, tag_storage: TagStorage) -> None:
        self._storage = storage
        self._user_storage = user_storage
        self._tag_storage = tag_storage

    async def create_task(self, data: TaskCreate) -> Task:
        if await self._user_storage.get(data.user_id) is None:
            raise UserNotFoundError(data.user_id)
        task = Task(
            user_id=data.user_id,
            title=data.title,
            description=data.description,
            tags=await self._tag_storage.get_or_build(data.tags),
        )
        return await self._storage.add(task)
    
    async def list_tasks(self, filters: TaskFilters) -> tuple[list[TaskSummaryRow], int]:
        builder = (
            TaskQueryBuilder()
            .with_status(filters.status)
            .with_tag(filters.tag)
            .with_search(filters.search)
            .paginate(filters.limit, filters.offset)
        )
        tasks = await self._storage.find(builder.build())
        total = await self._storage.count(builder.build_count())
        return tasks, total
    
    async def get_task(self, task_id: int) -> Task:
        task = await self._storage.get(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)
        return task

    async def update_task(self, task_id: int, data: TaskUpdate) -> Task:
        task = await self.get_task(task_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(task, field, value)
        return await self._storage.save(task)

    async def delete_task(self, task_id: int) -> None:
        task = await self.get_task(task_id)
        await self._storage.delete(task)

    async def add_tags(self, task_id: int, data: TagsAdd) -> Task:
        task = await self.get_task(task_id)
        for tag in await self._tag_storage.get_or_build(data.tags):
            if tag not in task.tags:
                task.tags.append(tag)
        return await self._storage.save(task)

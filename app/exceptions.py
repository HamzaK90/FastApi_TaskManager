from fastapi import status


class AppError(Exception):
    status_code = status.HTTP_400_BAD_REQUEST


class TaskNotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND

    def __init__(self, task_id: int) -> None:
        super().__init__(f"Task with id {task_id} was not found.")
        self.task_id = task_id


class UserNotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND

    def __init__(self, user_id: int) -> None:
        super().__init__(f"User with id {user_id} was not found.")
        self.user_id = user_id


class EmailAlreadyExistsError(AppError):
    status_code = status.HTTP_409_CONFLICT

    def __init__(self, email: str) -> None:
        super().__init__(f"A user with email {email} already exists.")
        self.email = email

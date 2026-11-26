from fastapi.testclient import TestClient


def query_count(response) -> int:
    return int(response.headers["X-Query-Count"])


def create_tasks(client: TestClient, user_id: int, amount: int) -> None:
    for number in range(amount):
        client.post("/tasks", json={"title": f"Task {number}", "user_id": user_id, "tags": ["work", f"tag{number}"]})


def test_list_tasks_uses_three_queries_however_many_tasks(client: TestClient, user_id: int) -> None:
    create_tasks(client, user_id, 2)
    few = query_count(client.get("/tasks"))

    create_tasks(client, user_id, 8)
    many = query_count(client.get("/tasks"))

    assert few == many == 3


def test_get_task_uses_two_queries(client: TestClient, user_id: int) -> None:
    task = client.post("/tasks", json={"title": "Report", "user_id": user_id, "tags": ["work"]}).json()

    assert query_count(client.get(f"/tasks/{task['id']}")) == 2


def test_user_tasks_uses_three_queries_however_many_tasks(client: TestClient, user_id: int) -> None:
    create_tasks(client, user_id, 5)

    assert query_count(client.get(f"/users/{user_id}/tasks")) == 3


def test_create_task_without_tags_skips_the_tag_query(client: TestClient, user_id: int) -> None:
    response = client.post("/tasks", json={"title": "Plain", "user_id": user_id})

    assert query_count(response) == 2
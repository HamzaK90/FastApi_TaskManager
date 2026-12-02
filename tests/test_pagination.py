from fastapi.testclient import TestClient


def create_tasks(client: TestClient, user_id: int, amount: int) -> None:
    for number in range(1, amount + 1):
        client.post("/tasks", json={"title": f"Task {number}", "user_id": user_id})


def titles(page: dict) -> list[str]:
    return [task["title"] for task in page["items"]]


def test_default_page(client: TestClient, user_id: int) -> None:
    create_tasks(client, user_id, 3)

    page = client.get("/tasks").json()

    assert page["total"] == 3
    assert page["limit"] == 20
    assert page["offset"] == 0
    assert titles(page) == ["Task 1", "Task 2", "Task 3"]


def test_limit_and_offset(client: TestClient, user_id: int) -> None:
    create_tasks(client, user_id, 5)

    page = client.get("/tasks?limit=2&offset=2").json()

    assert titles(page) == ["Task 3", "Task 4"]
    assert page["total"] == 5


def test_offset_past_the_end_returns_empty_items(client: TestClient, user_id: int) -> None:
    create_tasks(client, user_id, 2)

    page = client.get("/tasks?offset=10").json()

    assert page["items"] == []
    assert page["total"] == 2


def test_total_counts_only_filtered_tasks(client: TestClient, user_id: int) -> None:
    create_tasks(client, user_id, 3)
    client.post("/tasks", json={"title": "Tagged", "user_id": user_id, "tags": ["work"]})

    page = client.get("/tasks?tag=work&limit=1").json()

    assert page["total"] == 1
    assert titles(page) == ["Tagged"]


def test_limit_too_large_returns_422(client: TestClient) -> None:
    assert client.get("/tasks?limit=100000").status_code == 422


def test_limit_zero_returns_422(client: TestClient) -> None:
    assert client.get("/tasks?limit=0").status_code == 422


def test_negative_offset_returns_422(client: TestClient) -> None:
    assert client.get("/tasks?offset=-1").status_code == 422

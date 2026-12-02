from fastapi.testclient import TestClient


def test_list_returns_only_the_summary_fields(client: TestClient, user_id: int) -> None:
    client.post("/tasks", json={"title": "Report", "description": "Q3", "user_id": user_id, "tags": ["work"]})

    item = client.get("/tasks").json()["items"][0]

    assert set(item) == {"id", "title", "status"}


def test_list_status_reflects_completed(client: TestClient, user_id: int) -> None:
    task = client.post("/tasks", json={"title": "Report", "user_id": user_id}).json()
    client.patch(f"/tasks/{task['id']}", json={"completed": True})

    item = client.get("/tasks").json()["items"][0]

    assert item["status"] == "completed"


def test_new_task_status_is_pending(client: TestClient, user_id: int) -> None:
    client.post("/tasks", json={"title": "Report", "user_id": user_id})

    assert client.get("/tasks").json()["items"][0]["status"] == "pending"


def test_single_task_returns_full_details(client: TestClient, user_id: int) -> None:
    task = client.post("/tasks", json={"title": "Report", "description": "Q3", "user_id": user_id, "tags": ["work"]}).json()

    body = client.get(f"/tasks/{task['id']}").json()

    assert set(body) == {"id", "title", "description", "completed", "user_id", "created_at", "tags"}
    assert body["description"] == "Q3"
    assert body["tags"] == [{"id": body["tags"][0]["id"], "name": "work"}]

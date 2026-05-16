from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_create_user_returns_created_user():
    response = client.post("/users", json={"username": "alice", "age": 30})

    assert response.status_code == 201
    assert response.json() == {"id": 1, "username": "alice", "age": 30}


def test_get_existing_user_returns_user():
    created = client.post("/users", json={"username": "bob", "age": 25}).json()

    response = client.get(f"/users/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_missing_user_returns_404():
    response = client.get("/users/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_delete_user_and_reject_second_delete():
    created = client.post("/users", json={"username": "carol", "age": 41}).json()

    first_delete = client.delete(f"/users/{created['id']}")
    second_delete = client.delete(f"/users/{created['id']}")

    assert first_delete.status_code == 204
    assert first_delete.content == b""
    assert second_delete.status_code == 404
    assert second_delete.json() == {"detail": "User not found"}


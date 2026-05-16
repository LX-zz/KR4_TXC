import pytest
from httpx import ASGITransport, AsyncClient
from typing import Optional, Union

from app.main import app


def user_payload(faker, age: Optional[int] = None) -> dict[str, Union[int, str]]:
    return {
        "username": f"{faker.user_name()}_{faker.random_int(min=1000, max=9999)}",
        "age": age if age is not None else faker.random_int(min=19, max=80),
    }


@pytest.fixture
async def async_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.mark.asyncio
async def test_async_create_user_returns_201(async_client, faker):
    payload = user_payload(faker)

    response = await async_client.post("/users", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["username"] == payload["username"]
    assert body["age"] == payload["age"]


@pytest.mark.asyncio
async def test_async_get_existing_user_returns_200(async_client, faker):
    payload = user_payload(faker)
    created = (await async_client.post("/users", json=payload)).json()

    response = await async_client.get(f"/users/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


@pytest.mark.asyncio
async def test_async_get_missing_user_returns_404(async_client):
    response = await async_client.get("/users/404")

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


@pytest.mark.asyncio
async def test_async_delete_existing_user_returns_204(async_client, faker):
    created = (await async_client.post("/users", json=user_payload(faker))).json()

    response = await async_client.delete(f"/users/{created['id']}")

    assert response.status_code == 204
    assert response.content == b""


@pytest.mark.asyncio
async def test_async_second_delete_returns_404(async_client, faker):
    created = (await async_client.post("/users", json=user_payload(faker))).json()

    first_delete = await async_client.delete(f"/users/{created['id']}")
    second_delete = await async_client.delete(f"/users/{created['id']}")

    assert first_delete.status_code == 204
    assert second_delete.status_code == 404
    assert second_delete.json() == {"detail": "User not found"}


@pytest.mark.asyncio
async def test_async_boundary_age_is_accepted(async_client, faker):
    payload = user_payload(faker, age=0)

    response = await async_client.post("/users", json=payload)

    assert response.status_code == 201
    assert response.json()["age"] == 0

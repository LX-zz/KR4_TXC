from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_custom_exception_a_response():
    response = client.get("/errors/check-number/5")

    assert response.status_code == 400
    assert response.json() == {
        "error_code": "number_too_small",
        "message": "Number must be at least 10",
        "details": {"minimum": 10, "actual": 5},
    }


def test_custom_exception_b_response():
    response = client.get("/errors/resources/missing")

    assert response.status_code == 404
    assert response.json() == {
        "error_code": "resource_not_found",
        "message": "Resource 'missing' was not found",
        "details": {"resource_id": "missing"},
    }


def test_validated_user_payload_success():
    response = client.post(
        "/users/validated",
        json={
            "username": "verified_user",
            "age": 22,
            "email": "verified@example.com",
            "password": "password123",
        },
    )

    assert response.status_code == 201
    assert response.json() == {
        "username": "verified_user",
        "age": 22,
        "email": "verified@example.com",
        "phone": "Unknown",
    }


def test_validation_error_response_is_custom_and_informative():
    response = client.post(
        "/users/validated",
        json={
            "username": "young_user",
            "age": 18,
            "email": "not-an-email",
            "password": "short",
        },
    )

    body = response.json()
    error_locations = {tuple(error["loc"]) for error in body["details"]["errors"]}

    assert response.status_code == 422
    assert body["error_code"] == "validation_error"
    assert body["message"] == "Request validation failed"
    assert ("body", "age") in error_locations
    assert ("body", "email") in error_locations
    assert ("body", "password") in error_locations


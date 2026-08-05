import uuid

import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db


@pytest.fixture()
def client():
    app = create_app(TestConfig)

    with app.app_context():
        db.create_all()

    with app.test_client() as test_client:
        yield test_client

    with app.app_context():
        db.session.remove()
        db.drop_all()


def create_user(client, **overrides):
    payload = {
        "name": "Ada Lovelace",
        "age": 36,
        "address": "12 St. James's Square, London",
    }
    payload.update(overrides)
    return client.post("/users", json=payload)


def test_create_and_list_users(client):
    response = create_user(client)

    assert response.status_code == 201
    body = response.get_json()
    assert uuid.UUID(body["identifier"])
    assert body["name"] == "Ada Lovelace"
    assert body["age"] == 36
    assert body["address"] == "12 St. James's Square, London"

    response = client.get("/users")
    assert response.status_code == 200
    assert response.get_json() == {
        "count": 1,
        "users": [body],
    }


def test_list_users_with_limit_and_offset(client):
    first = create_user(client)
    second = create_user(client, name="Grace Hopper", age=85, address="Arlington, Virginia")
    create_user(client, name="John", age=29, address="London")

    response = client.get("/users?limit=2&offset=1")

    assert response.status_code == 200
    body = response.get_json()
    assert body["count"] == 3
    assert len(body["users"]) == 2
    assert body["users"][0]["name"] == "Grace Hopper"
    assert body["users"][1]["name"] == "John"


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_get_user(client):
    identifier = create_user(client).get_json()["identifier"]

    response = client.get(f"/users/{identifier}")

    assert response.status_code == 200
    assert response.get_json()["identifier"] == identifier


def test_put_replaces_user(client):
    identifier = create_user(client).get_json()["identifier"]

    response = client.put(
        f"/users/{identifier}",
        json={
            "name": "Grace Hopper",
            "age": 85,
            "address": "Arlington, Virginia",
        },
    )

    assert response.status_code == 200
    assert response.get_json() == {
        "identifier": identifier,
        "name": "Grace Hopper",
        "age": 85,
        "address": "Arlington, Virginia",
    }


def test_patch_partially_updates_user(client):
    identifier = create_user(client).get_json()["identifier"]

    response = client.patch(f"/users/{identifier}", json={"age": 37})

    assert response.status_code == 200
    body = response.get_json()
    assert body["identifier"] == identifier
    assert body["name"] == "Ada Lovelace"
    assert body["age"] == 37
    assert body["address"] == "12 St. James's Square, London"


def test_delete_user(client):
    identifier = create_user(client).get_json()["identifier"]

    response = client.delete(f"/users/{identifier}")
    assert response.status_code == 200
    assert response.get_json() == {"status": "deleted"}

    response = client.get(f"/users/{identifier}")
    assert response.status_code == 404
    assert response.get_json() == {"error": "User not found."}


def test_reject_invalid_payload(client):
    response = client.post(
        "/users",
        json={"name": "", "age": -1, "address": ""},
    )

    assert response.status_code == 400
    assert response.get_json() == {"error": "'name' must be a non-empty string."}


def test_reject_client_supplied_identifier(client):
    response = client.post(
        "/users",
        json={
            "identifier": str(uuid.uuid4()),
            "name": "Ada Lovelace",
            "age": 36,
            "address": "London",
        },
    )

    assert response.status_code == 400
    assert response.get_json() == {"error": "Unexpected field(s): identifier."}


def test_return_not_found_for_missing_user(client):
    response = client.get(f"/users/{uuid.uuid4()}")

    assert response.status_code == 404
    assert response.get_json() == {"error": "User not found."}

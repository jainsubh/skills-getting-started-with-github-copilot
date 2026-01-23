import copy
import pytest
from fastapi.testclient import TestClient

from src import app as app_module

client = TestClient(app_module.app)


orig_activities = copy.deepcopy(app_module.activities)


@pytest.fixture(autouse=True)
def reset_activities():
    app_module.activities.clear()
    app_module.activities.update(copy.deepcopy(orig_activities))
    yield


def test_get_activities():
    r = client.get("/activities")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, dict)
    assert "Basketball" in data


def test_signup_success():
    email = "tester@example.com"
    r = client.post("/activities/Chess Club/signup", params={"email": email})
    assert r.status_code == 200
    assert email in r.json().get("message", "")


def test_signup_existing_returns_400():
    existing = "michael@mergington.edu"
    r = client.post("/activities/Chess Club/signup", params={"email": existing})
    assert r.status_code == 400


def test_unregister_success():
    email = "temp@school.edu"
    # sign up first
    r1 = client.post("/activities/Chess Club/signup", params={"email": email})
    assert r1.status_code == 200

    # then unregister
    r2 = client.delete("/activities/Chess Club/participants", params={"email": email})
    assert r2.status_code == 200


def test_activity_not_found():
    r = client.post("/activities/NoSuchActivity/signup", params={"email": "a@b.com"})
    assert r.status_code == 404

import copy

import pytest
from fastapi.testclient import TestClient

from src.app import app, activities

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities():
    original = copy.deepcopy(activities)
    yield
    activities.clear()
    activities.update(original)


def test_root_redirects_to_static_index():
    response = client.get("/", follow_redirects=False)
    assert response.status_code in (302, 307)
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_all_activities():
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert "Chess Club" in data
    assert len(data) >= 4


def test_signup_adds_participant():
    response = client.post("/activities/Chess Club/signup", params={"email": "newstudent@mergington.edu"})
    assert response.status_code == 200
    assert "newstudent@mergington.edu" in activities["Chess Club"]["participants"]


def test_signup_duplicate_is_rejected():
    response = client.post("/activities/Chess Club/signup", params={"email": "michael@mergington.edu"})
    assert response.status_code == 400
    assert activities["Chess Club"]["participants"].count("michael@mergington.edu") == 1


def test_signup_unknown_activity_returns_404():
    response = client.post("/activities/Unknown Club/signup", params={"email": "someone@mergington.edu"})
    assert response.status_code == 404


def test_unregister_removes_participant():
    response = client.delete("/activities/Chess Club/unregister", params={"email": "michael@mergington.edu"})
    assert response.status_code == 200
    assert "michael@mergington.edu" not in activities["Chess Club"]["participants"]


def test_unregister_missing_participant_returns_400():
    response = client.delete("/activities/Chess Club/unregister", params={"email": "nobody@mergington.edu"})
    assert response.status_code == 400

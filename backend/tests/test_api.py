from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_algorithms():
    response = client.get("/api/v1/algorithms")
    assert response.status_code == 200
    payload = response.json()
    assert any(item["slug"] == "bubble-sort" for item in payload)


def test_run_ok():
    response = client.post(
        "/api/v1/algorithms/bubble-sort/run",
        json={"params": {"items": [5, 2, 8, 1]}},
    )
    assert response.status_code == 200

    payload = response.json()
    assert payload["slug"] == "bubble-sort"
    assert payload["total_steps"] == len(payload["steps"])
    assert payload["steps"][0]["event_type"] == "init"
    assert payload["steps"][-1]["event_type"] == "done"
    assert payload["steps"][-1]["state"]["items"] == [1, 2, 5, 8]
    assert payload["code"]["lines"][0].startswith("def bubble_sort")
    assert payload["truncated"] is False


def test_selection_sort_runs_with_its_own_code():
    response = client.post(
        "/api/v1/algorithms/selection-sort/run",
        json={"params": {"items": [4, 1, 3, 2]}},
    )
    assert response.status_code == 200

    payload = response.json()
    assert payload["filename"] == "selection_sort.py"
    assert payload["code"]["lines"][0].startswith("def selection_sort")
    assert payload["steps"][-1]["state"]["items"] == [1, 2, 3, 4]
    assert any(step["event_type"] == "select" for step in payload["steps"])


def test_both_algorithms_are_listed():
    response = client.get("/api/v1/algorithms")
    slugs = {item["slug"] for item in response.json()}
    assert {"bubble-sort", "selection-sort"} <= slugs


def test_unknown_algorithm():
    response = client.post(
        "/api/v1/algorithms/nope/run",
        json={"params": {"items": [1, 2]}},
    )
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_rejects_too_short():
    response = client.post(
        "/api/v1/algorithms/bubble-sort/run",
        json={"params": {"items": [1]}},
    )
    assert response.status_code == 422
    body = response.json()["error"]
    assert body["code"] == "VALIDATION_ERROR"
    assert body["field"] == "params.items"


def test_rejects_out_of_range():
    response = client.post(
        "/api/v1/algorithms/bubble-sort/run",
        json={"params": {"items": [1, 0, 3]}},
    )
    assert response.status_code == 422
    assert "超出范围" in response.json()["error"]["message"]


def test_rejects_non_integer():
    response = client.post(
        "/api/v1/algorithms/bubble-sort/run",
        json={"params": {"items": [1, "x", 3]}},
    )
    assert response.status_code == 422


@pytest.mark.parametrize("max_steps", [1, 5])
def test_truncation_still_terminates_with_done(max_steps):
    response = client.post(
        "/api/v1/algorithms/bubble-sort/run",
        json={"params": {"items": [9, 8, 7, 6, 5, 4, 3]}, "options": {"max_steps": max_steps}},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["truncated"] is True
    assert payload["steps"][-1]["event_type"] == "done"
    assert payload["total_steps"] == len(payload["steps"])


def test_rejects_bad_max_steps():
    response = client.post(
        "/api/v1/algorithms/bubble-sort/run",
        json={"params": {"items": [3, 1, 2]}, "options": {"max_steps": 0}},
    )
    assert response.status_code == 422


def test_error_shape_is_consistent():
    response = client.post("/api/v1/algorithms/nope/run", json={"params": {}})
    error = response.json()["error"]
    assert set(error) == {"code", "message", "field", "hint"}

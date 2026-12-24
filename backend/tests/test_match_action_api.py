from fastapi.testclient import TestClient

from main import app
from services.match_event_service import match_event_service


client = TestClient(app)


def setup_function() -> None:
    match_event_service._latest_action = None
    match_event_service._next_id = 1


def test_create_action() -> None:
    response = client.post(
        "/api/matches/action",
        json={
            "player": "playerA",
            "action": "punch",
        },
    )

    assert response.status_code == 201

    body = response.json()

    assert body["id"] == 1
    assert body["player"] == "playerA"
    assert body["action"] == "punch"
    assert "timestamp" in body


def test_create_action_accepts_combo_and_guard() -> None:
    for action in ("combo", "guard"):
        response = client.post(
            "/api/matches/action",
            json={
                "player": "playerB",
                "action": action,
            },
        )

        assert response.status_code == 201
        assert response.json()["action"] == action


def test_get_latest_action_before_creation() -> None:
    response = client.get(
        "/api/matches/latest-action",
    )

    assert response.status_code == 200
    assert response.json() == {
        "latest_action": None,
    }


def test_get_latest_action_after_creation() -> None:
    create_response = client.post(
        "/api/matches/action",
        json={
            "player": "playerB",
            "action": "guard",
        },
    )

    assert create_response.status_code == 201

    response = client.get(
        "/api/matches/latest-action",
    )

    assert response.status_code == 200

    latest_action = response.json()["latest_action"]

    assert latest_action["id"] == 1
    assert latest_action["player"] == "playerB"
    assert latest_action["action"] == "guard"
    assert "timestamp" in latest_action


def test_latest_action_is_updated() -> None:
    client.post(
        "/api/matches/action",
        json={
            "player": "playerA",
            "action": "punch",
        },
    )

    client.post(
        "/api/matches/action",
        json={
            "player": "playerB",
            "action": "combo",
        },
    )

    response = client.get(
        "/api/matches/latest-action",
    )

    assert response.status_code == 200

    latest_action = response.json()["latest_action"]

    assert latest_action["id"] == 2
    assert latest_action["player"] == "playerB"
    assert latest_action["action"] == "combo"


def test_create_action_rejects_invalid_player() -> None:
    response = client.post(
        "/api/matches/action",
        json={
            "player": "playerC",
            "action": "punch",
        },
    )

    assert response.status_code == 422


def test_create_action_rejects_invalid_action() -> None:
    response = client.post(
        "/api/matches/action",
        json={
            "player": "playerA",
            "action": "kick",
        },
    )

    assert response.status_code == 422

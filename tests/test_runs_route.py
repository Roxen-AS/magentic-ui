from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from magentic_ui.backend.datamodel import Message
from magentic_ui.backend.web.deps import get_db
from magentic_ui.backend.web.routes import runs as runs_routes


def _build_client(db: MagicMock) -> TestClient:
    app = FastAPI()
    app.include_router(runs_routes.router, prefix="/api/runs")
    app.dependency_overrides[get_db] = lambda: db
    return TestClient(app)


def test_get_run_messages_uses_asc_order_and_returns_data() -> None:
    db = MagicMock()
    db.get.return_value = SimpleNamespace(
        status=True,
        message=None,
        data=[{"id": 1, "content": "hello"}],
    )
    client = _build_client(db)

    res = client.get("/api/runs/42/messages")

    assert res.status_code == 200
    assert res.json() == {"status": True, "data": [{"id": 1, "content": "hello"}]}
    db.get.assert_called_once_with(
        Message, filters={"run_id": 42}, order="asc", return_json=False
    )


def test_get_run_messages_raises_500_when_query_fails() -> None:
    db = MagicMock()
    db.get.return_value = SimpleNamespace(
        status=False,
        message="db failure",
        data=None,
    )
    client = _build_client(db)

    res = client.get("/api/runs/42/messages")

    assert res.status_code == 500
    assert res.json()["detail"] == "db failure"

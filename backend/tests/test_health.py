"""
Smoke test for the health endpoint. Requires a reachable Postgres instance,
so this is intended to run inside docker-compose / CI with services up,
not in a bare unit-test environment.
"""
import os

import pytest


@pytest.mark.skipif(
    os.environ.get("RUN_INTEGRATION_TESTS") != "1",
    reason="Integration tests require a live database; set RUN_INTEGRATION_TESTS=1",
)
def test_health_endpoint():
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app)
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"

import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from finjournal.app import create_app

pytestmark = [
    pytest.mark.e2e,
    pytest.mark.skipif(not os.getenv("DATABASE_URL"), reason="needs PostgreSQL"),
]


@pytest.fixture(scope="module")
def client():
    with TestClient(create_app()) as c:
        yield c


def new(c):
    creds = dict(login="a" + uuid4().hex[:15], password=uuid4().hex)
    r = c.post("/api/v1/users", json=creds)
    assert r.status_code == 201, r.text
    return creds, {"Authorization": "Bearer " + r.json()["access"]}


def test_access(client):
    c = client
    body, h = new(c)
    assert c.post("/api/v1/users", json=body).status_code == 409
    r = c.post("/api/v1/sessions", json=body)
    assert r.status_code == 200
    assert (
        c.post("/api/v1/sessions/refresh", json={"refresh": r.json()["refresh"]}).status_code == 200
    )
    assert c.post("/api/v1/sessions", json=dict(body, password="wrong_password")).status_code == 401
    assert c.get("/api/v1/entries?month=2026-03").status_code == 401
    assert c.post("/api/v1/users", json=dict(body, role="admin")).status_code == 422


def test_month(client):
    c = client
    _, h = new(c)
    _, other = new(c)
    url = "/api/v1/entries"

    def send(body, key):
        return c.post(url, json=body, headers={**h, "Idempotency-Key": key})

    for day, amount, kind in [
        ("03-01", 4500000, "income"),
        ("04-01", 999, "expense"),
        ("03-31", 820000, "expense"),
    ]:
        body = dict(kind=kind, day="2026-" + day, category="Дом", amount=amount)
        key = str(uuid4())
        result = send(body, key)
        assert result.status_code == 201, result.text
        assert send(body, key).json() == result.json()
        assert send(dict(body, amount=123), key).status_code == 422
    assert c.get(url + "?month=2026-03&limit=1", headers=h).json()["total"] == 2
    assert c.get(url + "?month=2026-03", headers=other).json()["total"] == 0
    assert c.get(url + "?month=2026-13", headers=h).status_code == 422
    assert c.get(url + "?month=2026-03&limit=101", headers=h).status_code == 422
    for n in [500000, 820000]:
        assert (
            c.put(
                "/api/v1/limits", headers=h, json=dict(month="2026-03", amount=n, category="Дом")
            ).status_code
            == 200
        )
    report = "/api/v1/reports?month=2026-03"
    summary = c.get(report, headers=h).json()
    assert summary["net"] == 3680000 and summary["groups"][0]["left"] == 0
    loc = result.headers["location"]
    assert c.delete(loc, headers=other).status_code == 404
    assert c.delete(loc, headers=h).json()["state"] == "void"
    assert c.delete(loc, headers=h).status_code == 409
    assert c.get(report, headers=h).json()["net"] == 4500000


def test_system(client):
    r = client.get("/health", headers={"X-Request-Id": "demo-123"})
    assert r.json() == {"status": "ok"} and r.headers["X-Request-Id"] == "demo-123"
    assert client.get("/ready").status_code == 200
    assert "version" in client.get("/version").json()
    assert "http_duration_seconds" in client.get("/metrics").text
    client.app.state.draining = True
    try:
        assert client.get("/ready").status_code == 503
    finally:
        client.app.state.draining = False

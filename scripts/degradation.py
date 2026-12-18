"""Check the real API while Compose has stopped the optional cache."""

import json
from urllib.request import Request, urlopen
from uuid import uuid4

BASE = "http://127.0.0.1:8080"


def fetch(path, body=None, headers=None):
    data = json.dumps(body).encode() if body else None
    request = Request(
        BASE + path, data=data, headers={"Content-Type": "application/json", **(headers or {})}
    )
    with urlopen(request, timeout=8) as response:
        assert response.status == 200 or response.status == 201
        return json.load(response)


ready = fetch("/ready")
assert ready["status"] == "degraded" and not ready["checks"]["cache"], ready
pair = fetch("/api/v1/users", dict(login="failover_" + uuid4().hex[:12], password=uuid4().hex))
headers = {"Authorization": "Bearer " + pair["access"]}
fetch(
    "/api/v1/entries",
    dict(day="2026-03-19", category="Дом", kind="expense", amount=1234),
    {**headers, "Idempotency-Key": str(uuid4())},
)
for _ in range(10):
    assert fetch("/api/v1/reports?month=2026-03", headers=headers)["net"] == -1234
print("Cache down: degraded 200, write saved, 10/10 reports correct")

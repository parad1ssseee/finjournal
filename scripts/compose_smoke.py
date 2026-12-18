"""Exercise the local Compose stack. Sends only synthetic records to Mailpit."""

import json
import time
from urllib.request import Request, urlopen
from uuid import uuid4


def get(url):
    with urlopen(url, timeout=4) as r:
        return json.load(r)


def post(path, body, headers):
    req = Request(
        "http://127.0.0.1:8080/api/v1/" + path,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", **headers},
    )
    with urlopen(req, timeout=10) as r:
        return json.load(r)


def run():
    pair = post("users", dict(login="ci_" + uuid4().hex[:12], password=uuid4().hex), {})
    h = {"Authorization": "Bearer " + pair["access"], "Idempotency-Key": str(uuid4())}
    entry = dict(kind="expense", day="2026-03-19", category="Дом", amount=1250)
    assert post("entries", entry, h) == post("entries", entry, h)
    for _ in range(60):
        status = get("http://127.0.0.1:8080/ready")
        if (
            status["status"] == "ready"
            and get("http://127.0.0.1:8025/api/v1/messages")["total"] >= 1
        ):
            print("PostgreSQL + Valkey + RabbitMQ + worker + Mailpit OK")
            return
        time.sleep(2)
    raise RuntimeError("No confirmed delivery within the timeout")


if __name__ == "__main__":
    run()

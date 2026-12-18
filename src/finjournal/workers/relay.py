"""PostgreSQL outbox to RabbitMQ, plus two independent consumers."""

import json
import random
import signal
import smtplib
from datetime import UTC, datetime
from email.message import EmailMessage
from threading import Event
from uuid import uuid4

import pika
from redis import Redis
from redis.exceptions import RedisError

from ..adapters.store import pool
from ..config import Settings
from ..observability.metrics import log
from ..observability.tracing import setup

STOP = Event()
TOPIC = "journal"
QUEUES = ("mail", "invalidate")
KINDS = {"EntryAdded", "EntryVoided", "LimitSet"}
RELEASE = (
    "if redis.call('get',KEYS[1])==ARGV[1] then return redis.call('del',KEYS[1]) else return 0 end"
)
FINISH = "if redis.call('get',KEYS[1])==ARGV[1] then return redis.call('set',KEYS[1],'done','EX',604800) else return 0 end"


def declare(ch):
    ch.exchange_declare(exchange=TOPIC, exchange_type="topic", durable=True)
    for q in QUEUES:
        ch.queue_declare(queue=q, durable=True)
        ch.queue_bind(exchange=TOPIC, queue=q, routing_key="journal.*")
        ch.queue_declare(queue=q + ".dead", durable=True)
        ch.queue_declare(
            queue=q + ".retry",
            durable=True,
            arguments={"x-dead-letter-exchange": "", "x-dead-letter-routing-key": q},
        )
    ch.basic_qos(prefetch_count=8)
    ch.confirm_delivery()


def send(ch, queue, data, delay=None, exchange=""):
    props = pika.BasicProperties(
        content_type="application/json",
        delivery_mode=2,
        message_id=str(data["id"]),
        expiration=str(delay) if delay else None,
    )
    ch.basic_publish(
        exchange=exchange,
        routing_key=queue,
        body=json.dumps(data, default=str).encode(),
        properties=props,
        mandatory=True,
    )


def relay(db, ch):
    with db.transaction():
        rows = db.execute("""SELECT id,owner,kind,item_id,month,version FROM outbox
    WHERE sent_at IS NULL ORDER BY created_at LIMIT 20 FOR UPDATE SKIP LOCKED""").fetchall()
        for row in rows:
            send(ch, "journal." + row["kind"], row, exchange=TOPIC)
            db.execute("UPDATE outbox SET sent_at=now() WHERE id=%s", (row["id"],))


def action(q, data, cache, cfg):
    if q == "invalidate":
        cache.delete(f"report:{data['owner']}:{data['month']}:{data['version'] - 1}")
        return
    msg = EmailMessage()
    msg["From"] = "journal@example.invalid"
    msg["To"] = f"reader-{int(data['owner'])}@example.invalid"
    msg["Subject"] = "Изменение личного журнала"
    msg.set_content(
        {
            "EntryAdded": "Операция записана.",
            "EntryVoided": "Операция отменена.",
            "LimitSet": "Лимит изменён.",
        }[data["kind"]]
    )
    with smtplib.SMTP(cfg.smtp_host, cfg.smtp_port, timeout=3) as smtp:
        smtp.send_message(msg)


def process(q, data, cache, cfg):
    if data["kind"] not in KINDS:
        return
    key = f"handled:{q}:{data['id']}"
    token = str(uuid4())
    if not cache.set(key, token, nx=True, ex=30):
        if cache.get(key) == b"done":
            return
        raise TimeoutError("busy")
    try:
        action(q, data, cache, cfg)
        if not cache.eval(FINISH, 1, key, token):
            raise TimeoutError("lost lease")
    except Exception:
        cache.eval(RELEASE, 1, key, token)
        raise


def consume(ch, q, method, body, cache, cfg):
    data: dict = {"id": str(uuid4()), "kind": "invalid"}
    try:
        raw = json.loads(body)
        if not isinstance(raw, dict) or not {"id", "kind"} <= raw.keys():
            raise ValueError()
        data = raw
        process(q, data, cache, cfg)
    except Exception as exc:
        tries = int(data.get("attempt", 0)) + 1
        data.update(
            attempt=tries, reason=type(exc).__name__, failed_at=datetime.now(UTC).isoformat()
        )
        temporary = isinstance(exc, (RedisError, OSError))
        if isinstance(exc, smtplib.SMTPResponseException):
            temporary = 400 <= exc.smtp_code < 500
        if temporary and tries < cfg.attempts:
            send(ch, q + ".retry", data, 1000 * 2**tries + random.randint(0, 500))
        else:
            send(ch, q + ".dead", data)
    ch.basic_ack(delivery_tag=method.delivery_tag)


def run():
    cfg = Settings()
    provider = setup(None, cfg)
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: STOP.set())
    cache = Redis.from_url(
        cfg.cache_url.get_secret_value(), socket_timeout=1, socket_connect_timeout=1
    )
    with pool(cfg.database_url.get_secret_value()) as dbpool:
        while not STOP.is_set():
            try:
                params = pika.URLParameters(cfg.broker_url.get_secret_value())
                params.blocked_connection_timeout = 5
                with pika.BlockingConnection(params) as con:
                    ch = con.channel()
                    declare(ch)
                    while not STOP.is_set():
                        with dbpool.connection() as db:
                            relay(db, ch)
                        for q in QUEUES:
                            method, _, body = ch.basic_get(queue=q, auto_ack=False)
                            if method:
                                consume(ch, q, method, body, cache, cfg)
                        con.process_data_events(time_limit=0.1)
            except Exception as exc:
                log("relay_unavailable", "WARNING", reason=type(exc).__name__)
                STOP.wait(2)
    cache.close()
    if provider:
        provider.shutdown()


if __name__ == "__main__":
    run()

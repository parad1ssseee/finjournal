import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from finjournal.workers import relay

pytestmark = pytest.mark.unit
cfg = SimpleNamespace(attempts=3, smtp_host="localhost", smtp_port=1025)
data = dict(id="test", kind="EntryAdded", owner=1, month="2026-03", version=2)


def test_event():
    cache = Mock()
    relay.process("invalidate", data, cache, cfg)
    cache.delete.assert_called_once_with("report:1:2026-03:1")
    cache.set.return_value = False
    cache.get.return_value = b"done"
    relay.process("invalidate", data, cache, cfg)
    assert cache.delete.call_count == 1
    cache.get.return_value = b"working"
    with pytest.raises(TimeoutError):
        relay.process("mail", data, cache, cfg)


def test_unknown():
    relay.process("mail", dict(kind="unknown"), None, cfg)


@pytest.mark.parametrize(
    "error,attempt,route",
    [
        (TimeoutError(), 0, "mail.retry"),
        (TimeoutError(), 2, "mail.dead"),
        (ValueError(), 0, "mail.dead"),
        (relay.RedisError(), 0, "mail.retry"),
    ],
)
def test_failure(monkeypatch, error, attempt, route):
    ch = Mock()
    monkeypatch.setattr(relay, "action", Mock(side_effect=error))
    cache = Mock()
    relay.consume(
        ch,
        "mail",
        SimpleNamespace(delivery_tag=1),
        json.dumps(dict(data, attempt=attempt)),
        cache,
        cfg,
    )
    kwargs = ch.basic_publish.call_args.kwargs
    assert kwargs["routing_key"] == route and kwargs["exchange"] == ""
    assert json.loads(kwargs["body"])["attempt"] == attempt + 1
    ch.basic_ack.assert_called_once()
    assert cache.eval.call_args.args[0] == relay.RELEASE


def test_publish():
    ch = Mock()
    relay.declare(ch)
    db = Mock()
    from contextlib import nullcontext

    db.transaction.return_value = nullcontext()
    db.execute.return_value.fetchall.return_value = [data]
    relay.relay(db, ch)
    assert ch.basic_publish.call_args.kwargs["routing_key"] == "journal.EntryAdded"
    assert ch.basic_publish.call_args.kwargs["properties"].delivery_mode == 2


def test_mail(monkeypatch):
    from unittest.mock import MagicMock

    smtp = MagicMock()
    monkeypatch.setattr(relay.smtplib, "SMTP", smtp)
    relay.process("mail", data, Mock(), cfg)
    msg = smtp.return_value.__enter__.return_value.send_message.call_args.args[0]
    assert "записана" in msg.get_content()

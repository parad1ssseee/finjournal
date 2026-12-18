from contextlib import nullcontext
from dataclasses import replace
from datetime import date

import pytest
from pydantic import ValidationError

from finjournal.api.schemas import Create
from finjournal.api.security import Auth
from finjournal.config import Settings
from finjournal.domain.model import MAX_AMOUNT, Budget, Entry, Fault, period, summarize
from finjournal.services.ledger import Ledger

pytestmark = pytest.mark.unit
item = Entry(0, date(2026, 3, 1), "expense", "Дом", 120)


def settings(**kw):
    return Settings(
        _env_file=None,
        app_env="local",
        database_url="postgresql://db",
        broker_url="amqp://broker",
        cache_url="redis://cache",
        jwt_secret="x" * 40,
        **kw,
    )


@pytest.mark.parametrize("port", [0, 65536, 70000, "abc"], ids=["zero", "above", "large", "text"])
def test_bad_port(port):
    with pytest.raises(ValidationError):
        settings(port=port)


@pytest.mark.parametrize("port", [1, 8000, 65535])
def test_port(port):
    assert settings(port=port).port == port


def test_required(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_unknown(tmp_path):
    p = tmp_path / "settings"
    p.write_text("PORTT=12")
    with pytest.raises(ValidationError):
        Settings(_env_file=p)


@pytest.mark.parametrize("n", [-1, 0, MAX_AMOUNT + 1])
def test_invalid_amount(n):
    with pytest.raises(Fault):
        replace(item, amount=n)
    with pytest.raises(Fault):
        Budget("Дом", n)


@pytest.mark.parametrize("n", [1, 2, MAX_AMOUNT - 1, MAX_AMOUNT])
def test_valid(n):
    assert replace(item, amount=n).amount == n


@pytest.mark.parametrize("n", [0, -1, 1.2, True, "100", MAX_AMOUNT + 1])
def test_invalid_input(n):
    with pytest.raises(ValidationError):
        Create(kind="income", amount=n, category="Дом", day="2026-03-01")


def test_summary():
    r = summarize(
        [
            ("income", "Дом", 4500000),
            ("expense", "Продукты", 640000),
            ("expense", "Транспорт", 180000),
        ],
        [],
    )
    assert (r["income"], r["expense"], r["net"]) == (4500000, 820000, 3680000)
    assert r["groups"][0]["category"] == "Продукты"


def test_ties():
    r = summarize([("expense", "Я", 20), ("expense", "А", 20)], [])
    assert [x["category"] for x in r["groups"]] == ["А", "Я"]


def test_empty():
    assert summarize([], []) == dict(income=0, expense=0, net=0, groups=[])


@pytest.mark.parametrize("spent,left", [(0, 100), (99, 1), (100, 0), (101, -1)])
def test_limit(spent, left):
    assert (
        summarize([("expense", "Дом", spent)] if spent else [], [Budget("Дом", 100)])["groups"][0][
            "left"
        ]
        == left
    )


@pytest.mark.parametrize(
    "month,end", [("2024-02", "2024-03-01"), ("2026-12", "2027-01-01"), ("2026-11", "2026-12-01")]
)
def test_period(month, end):
    assert period(month)[1].isoformat() == end


class Fake:
    def __init__(self):
        self.row = None
        self.events = []

    def transaction(self):
        return nullcontext()

    def insert(self, owner, key, value):
        new = self.row is None
        if new:
            self.row = replace(value, id=1)
        return self.row, new

    def get(self, entry_id):
        return (1, self.row) if self.row else None

    def void(self, entry_id):
        self.row = self.row.cancel()

    def event(self, *args):
        self.events.append(args)

    def set_limit(self, *args):
        return 2

    def totals(self, *args):
        return [], []

    def version(self, owner):
        return 1

    def history(self, *args):
        return {"items": [], "total": 0}


def test_entry():
    repo = Fake()
    service = Ledger(repo)
    assert service.add(1, "k", item) == service.add(1, "k", item)
    assert repo.events == [(1, "EntryAdded", 1, "2026-03")]
    with pytest.raises(Fault, match="key-reused"):
        service.add(1, "k", replace(item, amount=3))
    assert len(repo.events) == 1


def test_void():
    repo = Fake()
    service = Ledger(repo)
    with pytest.raises(Fault, match="missing"):
        service.cancel(1, 1)
    service.add(1, "k", item)
    with pytest.raises(Fault, match="missing"):
        service.cancel(2, 1)
    assert service.cancel(1, 1).state == "void"
    with pytest.raises(Fault, match="already-void"):
        service.cancel(1, 1)
    assert len(repo.events) == 2


def test_plan():
    repo = Fake()
    service = Ledger(repo)
    service.budget(1, "2026-03", Budget("Дом", 550))
    assert repo.events == [(1, "LimitSet", 2, "2026-03")]
    assert service.report(1, "2026-03")["net"] == 0
    assert service.history(1, "2026-03", 5, 0)["items"] == []


def test_access():
    auth = Auth(settings(login_rate=1))
    pair = auth.issue(42)
    for typ in pair:
        assert auth.verify(pair[typ], typ) == 42
    with pytest.raises(Fault):
        auth.verify(pair["refresh"], "access")
    with pytest.raises(Fault):
        auth.verify("x", "access")
    auth.throttle("local")
    with pytest.raises(Fault, match="rate"):
        auth.throttle("local")

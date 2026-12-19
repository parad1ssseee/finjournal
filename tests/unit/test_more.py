from time import time

import jwt
import pytest

from finjournal.api.security import Auth
from finjournal.config import Settings
from finjournal.domain.model import Budget, period, summarize

pytestmark = pytest.mark.unit


def test_token_time():
    secret = "unit-test-only-" * 4
    cfg = Settings(
        _env_file=None,
        app_env="local",
        database_url="postgresql://db",
        broker_url="amqp://broker",
        cache_url="redis://cache",
        jwt_secret=secret,
    )
    for typ, token in Auth(cfg).issue(1).items():
        claims = jwt.decode(token, secret, algorithms=["HS256"])
        assert claims["exp"] - claims["iat"] == {"access": 900, "refresh": 604800}[typ]
        assert claims["iat"] <= time()




@pytest.mark.parametrize(
    "kind,month,budget",
    [
        ("income", "01", True),
        ("income", "02", False),
        ("expense", "01", False),
        ("expense", "02", True),
    ],
)
def test_pairs(kind, month, budget):
    first, _ = period("2026-" + month)
    assert first.month == int(month)
    result = summarize([(kind, "Дом", 100)], [Budget("Дом", 200)] if budget else [])
    assert result["net"] == (100 if kind == "income" else -100)
    assert bool(result["groups"]) == (budget or kind == "expense")

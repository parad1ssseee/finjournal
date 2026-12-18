"""Pin observed ordering and presentation before separating aggregation."""

import pytest

from finjournal.domain.model import Budget, summarize

pytestmark = pytest.mark.unit


def test_observed_order():
    result = summarize(
        [("expense", "Я", 50), ("expense", "А", 50), ("expense", "Дом", 60)], [Budget("План", 40)]
    )
    assert [g["category"] for g in result["groups"]] == ["Дом", "А", "Я", "План"]
    assert result["groups"][0]["left"] == 0
    assert result["groups"][-1]["left"] == 40


def test_only_income():
    assert summarize([("income", "Прочее", 100)], []) == {
        "net": 100,
        "expense": 0,
        "income": 100,
        "groups": [],
    }

from dataclasses import dataclass
from datetime import date

MAX_AMOUNT = 99_999_999_999


class Fault(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class Entry:
    id: int
    day: date
    kind: str
    category: str
    amount: int
    state: str = "active"

    def __post_init__(self):
        if not 1 <= self.amount <= MAX_AMOUNT or self.kind not in ("income", "expense"):
            raise Fault("invalid")

    def cancel(self):
        if self.state != "active":
            raise Fault("already-void")
        return Entry(self.id, self.day, self.kind, self.category, self.amount, "void")


@dataclass(frozen=True)
class Budget:
    category: str
    amount: int

    def __post_init__(self):
        if not 1 <= self.amount <= MAX_AMOUNT:
            raise Fault("invalid")

    def remaining(self, spent: int) -> int:
        return self.amount - spent


def period(month: str) -> tuple[date, date]:
    first = date.fromisoformat(month + "-01")
    return first, date(first.year + first.month // 12, first.month % 12 + 1, 1)


def summarize(rows, plans):
    income = 0
    groups: dict[str, int] = {}
    for kind, category, amount in rows:
        if kind == "income":
            income += amount
        else:
            groups[category] = groups.get(category, 0) + amount
    expense = sum(groups.values())
    return dict(
        income=income, expense=expense, net=income - expense, groups=rank_categories(groups, plans)
    )


def rank_categories(groups: dict[str, int], plans):
    result: list[dict] = []
    limits = {item.category: item for item in plans}
    for category in groups.keys() | limits.keys():
        spent = groups.get(category, 0)
        limit = limits.get(category)
        result.append(
            dict(
                category=category,
                spent=spent,
                limit=limit.amount if limit else 0,
                left=limit.remaining(spent) if limit else 0,
            )
        )
    result.sort(key=lambda g: (-g["spent"], g["category"]))
    return result

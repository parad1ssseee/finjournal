"""Small deterministic arithmetic mutation suite, without editing the sources."""

import sys
import types
from pathlib import Path

src = Path("src/finjournal/domain/model.py").read_text(encoding="utf8")
changes = [
    ("income - expense", "income + expense"),
    ("self.amount - spent", "self.amount + spent"),
    ("1 <= self.amount", "1 < self.amount"),
    ("<= MAX_AMOUNT", "< MAX_AMOUNT"),
    ('self.state != "active"', 'self.state == "active"'),
    ("month % 12 + 1", "month % 12 + 2"),
    ("income += amount", "income -= amount"),
    ('-g["spent"]', 'g["spent"]'),
    ("groups.get(category, 0) + amount", "groups.get(category, 0) - amount"),
    ("year + first.month // 12", "year + first.month // 13"),
]


def check(m):
    from datetime import date

    for x in (1, 99999999999):
        assert m.Entry(1, date(2026, 1, 1), "expense", "Дом", x).cancel().state == "void"
    assert m.period("2026-12")[1] == date(2027, 1, 1)
    report = m.summarize(
        [("expense", "A", 12), ("expense", "B", 24), ("income", "C", 48)], [m.Budget("B", 30)]
    )
    assert report["net"] == 12 and report["groups"][0] == dict(
        category="B", spent=24, limit=30, left=6
    )


def load(text):
    mod = types.ModuleType("experiment")
    sys.modules["experiment"] = mod
    exec(compile(text, "experiment", "exec"), mod.__dict__)
    return mod


check(load(src))
killed = 0
for old, new in changes:
    assert old in src, old
    try:
        check(load(src.replace(old, new, 1)))
    except Exception:
        print("killed", old)
        killed += 1
    else:
        print("survived", old)
print(f"{killed}/{len(changes)}")
assert killed / len(changes) >= 0.70

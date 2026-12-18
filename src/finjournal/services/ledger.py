from ..domain.model import Budget, Entry, Fault, summarize
from ..ports.repository import Repository


class Ledger:
    def __init__(self, repo: Repository, cache=None):
        self.repo = repo
        self.cache = cache

    def add(self, owner: int, key: str, item: Entry) -> Entry:
        with self.repo.transaction():
            row, new = self.repo.insert(owner, key, item)
            if (row.day, row.category, row.kind, row.amount) != (
                item.day,
                item.category,
                item.kind,
                item.amount,
            ):
                raise Fault("key-reused")
            if new:
                self.repo.event(owner, "EntryAdded", row.id, row.day.isoformat()[:7])
            return row

    def cancel(self, owner: int, entry_id: int) -> Entry:
        with self.repo.transaction():
            pair = self.repo.get(entry_id)
            if pair is None or pair[0] != owner:
                raise Fault("missing")
            item = pair[1].cancel()
            self.repo.void(item.id)
            self.repo.event(owner, "EntryVoided", item.id, item.day.isoformat()[:7])
            return item

    def budget(self, owner: int, month: str, budget: Budget):
        with self.repo.transaction():
            ident = self.repo.set_limit(owner, month, budget)
            self.repo.event(owner, "LimitSet", ident, month)

    def report(self, owner: int, month: str):
        with self.repo.transaction():
            key = f"report:{owner}:{month}:{self.repo.version(owner)}"
            if self.cache is not None:
                hit = self.cache.read(key)
                if hit is not None:
                    return hit
            data = summarize(*self.repo.totals(owner, month))
        if self.cache is not None:
            self.cache.write(key, data)
        return data

    def history(self, owner: int, month: str, limit: int, offset: int):
        return self.repo.history(owner, month, limit, offset)

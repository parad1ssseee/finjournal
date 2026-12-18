import ast
import re
import subprocess
from pathlib import Path

import yaml

names = subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0")
for path in "README.md CONTRIBUTING.md LICENSE .gitignore .editorconfig docs/lab-01/lab-01-requirements.md docs/lab-01/lab-01-process.md docs/lab-01/lab-01-changelog.md docs/lab-01/lab-01-gantt.md docs/lab-01/lab-01-roadmap.md docs/lab-01/lab-01-customer-journey-map.md docs/lab-01/lab-01-user-story-map.md docs/lab-04/api/lab-04-openapi.yaml .github/workflows/ci.yml".split():
    assert path in names and Path(path).stat().st_size, path
for name in filter(None, names):
    p = Path(name)
    assert p.name not in (".env", "local.env") and p.suffix not in (".pem", ".key", ".dump"), p
    if p.suffix in (".yaml", ".yml"):
        yaml.safe_load(p.read_text(encoding="utf8"))
    if p.suffix == ".md":
        text = p.read_text(encoding="utf8")
        assert text.endswith("\n") and not re.search(
            r"^(<<<<<<<|=======|>>>>>>>)|[ \t]+$", text, re.M
        ), p
        for link in re.findall(r"\]\(([^)]+)\)", text):
            if not link.startswith(("https://", "http://", "#")):
                assert (p.parent / link.split("#")[0]).exists(), (p, link)
    if p.parent.name == "adr" and p.name != "README.md":
        text = p.read_text(encoding="utf8")
        for h in ["Статус", "Контекст", "Варианты", "Решение", "Последствия", "Пересмотр"]:
            assert h in text, (name, h)
        assert p.name in Path("docs/lab-02/adr/README.md").read_text(encoding="utf8")
    if p.suffix == ".vue":
        assert "v-html" not in p.read_text(encoding="utf8")
    if p.parent.name in ("domain", "services") and p.suffix == ".py":
        text = p.read_text(encoding="utf8")
        for n in ast.walk(ast.parse(text)):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                modules = (
                    [n.module or ""] if isinstance(n, ast.ImportFrom) else [i.name for i in n.names]
                )
                for m in modules:
                    assert not set(m.split(".")) & {
                        "fastapi",
                        "psycopg",
                        "redis",
                        "pika",
                        "adapters",
                        "api",
                        "workers",
                        "security",
                    }, (p, m)
        assert not re.search(r"\b(Booking|Seat|WalletBalance)\b", text)
model = Path("src/finjournal/domain/model.py").read_text(encoding="utf8")
assert (
    "def rank_categories(" in model and "result.sort" not in model.split("def rank_categories(")[0]
)
print("Documents, boundaries and language OK")

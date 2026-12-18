# ЛР 03. Сервис и проектирование кода

Каркас FastAPI, /health и /version, доменные правила и сценарии.

## Файлы этой работы

- [lab-03-refactoring.md](lab-03-refactoring.md)
- [app.py](../../src/finjournal/app.py)
- [model.py](../../src/finjournal/domain/model.py)
- [ledger.py](../../src/finjournal/services/ledger.py)
- [test_characterization.py](../../tests/unit/test_characterization.py)

## Проверка

Из корня проекта выполнить `uv sync --frozen` и `uv run pytest -q tests/unit/test_characterization.py`.

[Изменения относительно ЛР 02](https://github.com/parad1ssseee/finjournal/compare/lab-02...lab-03).

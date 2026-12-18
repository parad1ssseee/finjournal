# ЛР 05. Инженерия качества

Модульные, контрактные и интеграционные проверки, измерения и эксперимент с мутациями.

## Файлы этой работы

- [lab-05-experiment.txt](lab-05-experiment.txt)
- [lab-05-flaky-tests.md](testing/lab-05-flaky-tests.md)
- [lab-05-strategy.md](testing/lab-05-strategy.md)
- [tests](../../tests)
- [experiment.py](../../scripts/experiment.py)
- [mutations.py](../../scripts/mutations.py)

## Проверка

Из корня проекта выполнить `uv run pytest -q tests/unit tests/contract` и `uv run python scripts/mutations.py`.

[Изменения относительно ЛР 04](https://github.com/parad1ssseee/finjournal/compare/lab-04...lab-05).

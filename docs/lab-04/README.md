# ЛР 04. PostgreSQL и HTTP API

Миграции PostgreSQL, OpenAPI, проверка владельца и идемпотентности.

## Файлы этой работы

- [lab-04-0006-data-access.md](adr/lab-04-0006-data-access.md)
- [lab-04-openapi.yaml](api/lab-04-openapi.yaml)
- [lab-04-data-notes.md](lab-04-data-notes.md)
- [versions](../../migrations/versions)
- [routes.py](../../src/finjournal/api/routes.py)
- [store.py](../../src/finjournal/adapters/store.py)

## Проверка

Применить миграции к тестовой PostgreSQL и открыть `/docs`. OpenAPI в папке ЛР 4 задаёт договор.

[Изменения относительно ЛР 03](https://github.com/parad1ssseee/finjournal/compare/lab-03...lab-04).

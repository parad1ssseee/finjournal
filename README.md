# Сальдо · личные финансы

[![Проверки](https://github.com/parad1ssseee/finjournal/actions/workflows/ci.yml/badge.svg)](https://github.com/parad1ssseee/finjournal/actions/workflows/ci.yml)

Веб-приложение для учёта и анализа финансов физических лиц. Отдельный журнал владельца, доходы и расходы в рублях, история по месяцам, отмена ошибочного ввода и планы по категориям.

**Ситник Роман · ИВТ-234 · ОмГТУ · Технологии разработки программных систем**

[Пояснительная записка](docs/coursework.md) · [Что проверено по девяти работам](docs/acceptance.md) · [Результаты испытаний](docs/testing/strategy.md)

![Мартовский журнал с доходом 45 000 рублей и расходами 8 200 рублей](docs/demo.png)

## Запуск

Нужны Git, Python 3.12 и Docker с Compose v2. Откройте терминал, в Windows можно использовать терминал VS Code. Сценарий configure.py создаёт локальные случайные параметры при первой установке. Повторно используйте тот же .env, иначе пароли могут разойтись с сохранённым томом.

```bash
git clone https://github.com/parad1ssseee/finjournal.git
cd finjournal
python scripts/configure.py
docker compose up -d --build
docker compose ps -a
```

Откройте [приложение](http://127.0.0.1:8080). Нажмите **Открыть учебный пример**. Март 2026 даёт итог +36 800 ₽. После отмены транспорта получится +38 600 ₽. Переключитесь на апрель и проверьте пустой месяц. Для постоянного учебного журнала создайте отдельную учётную запись в приложении. После обновления страницы войдите снова. Вводите только синтетические данные и используйте отдельный учебный пароль.

- [Живость](http://127.0.0.1:8080/health), [готовность](http://127.0.0.1:8080/ready), [версия](http://127.0.0.1:8080/version).
- [Учебная почта Mailpit](http://127.0.0.1:8025) доступна в Compose. Письма в интернет не отправляются.
- Для остановки `docker compose down`. Данные в именованных томах остаются.
- Для метрик задайте собственный GRAFANA_PASSWORD в .env и выполните `docker compose -f compose.yaml -f compose.observability.yaml up -d`. Grafana — порт 3000, Prometheus — 9090, Jaeger — 16686.

## Как устроен проект

- [Сервер](src/finjournal/) — Python, FastAPI, Pydantic, PostgreSQL, psycopg, Alembic.
- [Клиент](frontend/) — Vue 3, Vite, Ajv, Nginx.
- [События](src/finjournal/workers/relay.py) — transactional outbox, RabbitMQ, Valkey, SMTP в Mailpit.
- [CI](.github/workflows/ci.yml) — программные проверки, PostgreSQL, Chrome, диаграммы и Docker Compose. [Поставка](docs/runbooks/deploy.md) требует отдельного стенда.

## Изменения и тесты

В новой чистой копии с Python 3.12, uv и Node 24 выполните команды ниже. Быстрые тесты не требуют работающей базы. Сквозные и интеграционные проверки выполняются в CI на одноразовой базе.

```bash
git switch -c docs/clarify-month
uv sync --frozen
uv run pre-commit install
uv run python scripts/check.py
uv run pytest -q tests/unit tests/contract
uv run python scripts/mutations.py
cd frontend
npm ci
npm run generate
npm test
npm run build
cd ..
```

После редактирования посмотрите `git diff`, добавьте только нужные файлы через `git add`, зафиксируйте их и отправьте ветку. Откройте PR. [Формат коммитов и ревью](CONTRIBUTING.md). Для запуска хуков активируйте окружение uv или используйте `uv run git commit`.

## Материалы

| Работа | Где искать |
| --- | --- |
| 1 | [Проблема и MVP](docs/requirements.md) · [CJM](docs/customer-journey-map.md) · [Истории](docs/user-story-map.md) · [План](docs/roadmap.md) · [Гант](docs/gantt.md) · [Процесс](docs/process.md) · [Изменения](docs/CHANGELOG.md) |
| 2 | [Архитектура](docs/architecture.md) · [Словарь](docs/domain/ubiquitous-language.md) · [Диаграммы](docs/architecture/README.md) · [Матрица](docs/traceability.md) |
| 3 | [Разделение сценариев](docs/refactoring.md) |
| 4 | [Данные](docs/data-notes.md) · [Контракт](docs/api/openapi.yaml) |
| 5 | [Стратегия испытаний](docs/testing/strategy.md) · [Протокол измерений](docs/experiment.txt) |
| 6 | [Доставка](docs/deployment-notes.md) · [Диагностика](docs/runbooks/troubleshooting.md) |
| 7 | [Цели](docs/slo.md) · [Оповещения](docs/runbooks/alerts.md) · [Аудит](docs/security-audit.md) |
| 8 | [Контракт клиента](docs/api/consumer-expectations.md) · [Тесты браузера](frontend/tests/e2e/) |
| 9 | [Самоаудит](docs/antipatterns/self-audit.md) · [Разбор](docs/architecture-review.md) · [Проектирование](docs/system-design.md) · [Ретроспектива](docs/retrospective.md) |

## Лицензия

[MIT](LICENSE).

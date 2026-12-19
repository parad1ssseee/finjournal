# Сальдо · личные финансы

[![Проверки](https://github.com/parad1ssseee/finjournal/actions/workflows/ci.yml/badge.svg)](https://github.com/parad1ssseee/finjournal/actions/workflows/ci.yml)

Веб-приложение для учёта и анализа финансов физических лиц. Отдельный журнал владельца, доходы и расходы в рублях, история по месяцам, отмена ошибочного ввода и планы по категориям.

**Ситник Роман · ИВТ-234 · ОмГТУ · Технологии разработки программных систем**

[Пояснительная записка](docs/lab-09/lab-09-coursework.md) · [Что проверено по девяти работам](docs/lab-09/lab-09-acceptance.md) · [Результаты испытаний](docs/lab-05/testing/lab-05-strategy.md)

![Мартовский журнал с доходом 45 000 рублей и расходами 8 200 рублей](docs/lab-08/lab-08-demo.png)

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

- [Сервер](src/finjournal) — Python, FastAPI, Pydantic, PostgreSQL, psycopg, Alembic.
- [Клиент](frontend) — Vue 3, Vite, Ajv, Nginx.
- [События](src/finjournal/workers/relay.py) — transactional outbox, RabbitMQ, Valkey, SMTP в Mailpit.
- [CI](.github/workflows/ci.yml) — программные проверки, PostgreSQL, Chrome, диаграммы и Docker Compose. [Поставка](docs/lab-06/runbooks/lab-06-deploy.md) требует отдельного стенда.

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

## Лабораторные работы

Ветки — последовательные учебные снимки, восстановленные по готовому проекту. Откройте ветку нужной лабораторной или её каталог. README каждой работы содержит ссылки на файлы и команды проверки.

| ЛР | Тема | Ветка GitHub | Материалы |
| --- | --- | --- | --- |
| 01 | Продукт и репозиторий | [lab-01](https://github.com/parad1ssseee/finjournal/tree/lab-01) | [Файлы ЛР 01](docs/lab-01/README.md) |
| 02 | Требования и архитектура | [lab-02](https://github.com/parad1ssseee/finjournal/tree/lab-02) | [Файлы ЛР 02](docs/lab-02/README.md) |
| 03 | Сервис и проектирование кода | [lab-03](https://github.com/parad1ssseee/finjournal/tree/lab-03) | [Файлы ЛР 03](docs/lab-03/README.md) |
| 04 | PostgreSQL и HTTP API | [lab-04](https://github.com/parad1ssseee/finjournal/tree/lab-04) | [Файлы ЛР 04](docs/lab-04/README.md) |
| 05 | Инженерия качества | [lab-05](https://github.com/parad1ssseee/finjournal/tree/lab-05) | [Файлы ЛР 05](docs/lab-05/README.md) |
| 06 | События и доставка | [lab-06](https://github.com/parad1ssseee/finjournal/tree/lab-06) | [Файлы ЛР 06](docs/lab-06/README.md) |
| 07 | Наблюдаемость | [lab-07](https://github.com/parad1ssseee/finjournal/tree/lab-07) | [Файлы ЛР 07](docs/lab-07/README.md) |
| 08 | Браузерный клиент | [lab-08](https://github.com/parad1ssseee/finjournal/tree/lab-08) | [Файлы ЛР 08](docs/lab-08/README.md) |
| 09 | Аудит и защита | [lab-09](https://github.com/parad1ssseee/finjournal/tree/lab-09) | [Файлы ЛР 09](docs/lab-09/README.md) |

## Лицензия

[MIT](LICENSE).

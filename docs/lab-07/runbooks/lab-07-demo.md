# Показ в Docker

Для чистого запуска используйте отдельную копию проекта и отдельное имя Compose. Не стирайте рабочий том. Перед показом убедитесь, что порты свободны. Выполните в новой копии `python scripts/configure.py` и добавьте собственный GRAFANA_PASSWORD в локальный .env без публикации.

```bash
docker compose -p journalshow -f compose.yaml -f compose.observability.yaml up -d --build
docker compose -p journalshow ps -a
```

Откройте http://127.0.0.1:8080 и нажмите «Открыть учебный пример». Дождитесь письма в http://127.0.0.1:8025. Введите 0 ₽, затем 12,50 ₽. Сверьте результат +36 787,50 ₽. Далее остановите только учебный кеш.

```bash
docker compose -p journalshow stop cache
curl http://127.0.0.1:8080/ready
python scripts/degradation.py
docker compose -p journalshow start cache
docker compose -p journalshow exec db psql -U journal -d journal -c "SELECT id,kind,item_id,created_at FROM audit_log ORDER BY id DESC LIMIT 5"
```

В Jaeger на http://127.0.0.1:16686 выберите finjournal и операцию GET /api/v1/reports. Найдите monthly.report и сравните длительность с SQL. В Grafana на http://127.0.0.1:3000 откройте «Сальдо». Сравните с логами `docker compose -p journalshow logs --tail 20 api`. Покажите запуск CI в GitHub Actions. В конце остановите именно демонстрационную среду.

```bash
docker compose -p journalshow -f compose.yaml -f compose.observability.yaml down
```

Эти команды относятся к полной контейнерной конфигурации. Упрощённый запуск Windows предназначен для сценария журнала и не запускает Grafana или почтовую очередь.

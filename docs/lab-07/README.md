# ЛР 07. Наблюдаемость

Готовность, трассировка, метрики, цели обслуживания и аудит.

## Файлы этой работы

- [lab-07-0007-transactional-outbox.md](adr/lab-07-0007-transactional-outbox.md)
- [lab-07-security-audit.md](lab-07-security-audit.md)
- [lab-07-slo.md](lab-07-slo.md)
- [lab-07-2026-12-18-load-fixture.md](postmortems/lab-07-2026-12-18-load-fixture.md)
- [lab-07-alerts.md](runbooks/lab-07-alerts.md)
- [lab-07-demo.md](runbooks/lab-07-demo.md)
- [lab-07-incident.md](runbooks/lab-07-incident.md)
- [compose.observability.yaml](../../compose.observability.yaml)
- [observability](../../observability)
- [degradation.py](../../scripts/degradation.py)

## Проверка

Вызвать `/health` и `/ready`, затем подключить стек наблюдения поверх Compose.

[Изменения относительно ЛР 06](https://github.com/parad1ssseee/finjournal/compare/lab-06...lab-07).

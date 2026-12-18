# ЛР 06. События и доставка

Outbox, RabbitMQ, Valkey, Docker Compose, образы и инструкции выпуска.

## Файлы этой работы

- [lab-06-deployment.mmd](architecture/lab-06-deployment.mmd)
- [lab-06-deployment-notes.md](lab-06-deployment-notes.md)
- [lab-06-deploy.md](runbooks/lab-06-deploy.md)
- [lab-06-troubleshooting.md](runbooks/lab-06-troubleshooting.md)
- [compose.yaml](../../compose.yaml)
- [Dockerfile](../../Dockerfile)
- [relay.py](../../src/finjournal/workers/relay.py)
- [deploy.yml](../../.github/workflows/deploy.yml)

## Проверка

Создать `.env` через `python scripts/configure.py`, затем выполнить `docker compose up -d --build`. Swagger доступен по `http://127.0.0.1:8080/docs`.

[Изменения относительно ЛР 05](https://github.com/parad1ssseee/finjournal/compare/lab-05...lab-06).

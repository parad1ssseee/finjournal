# syntax=docker/dockerfile:1.7
FROM python:3.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv UV_LINK_MODE=copy uv sync --frozen --no-dev --no-install-project
FROM python:3.12-slim
WORKDIR /app
ARG APP_VERSION=local
ENV APP_VERSION=$APP_VERSION PYTHONPATH=/app/src PATH="/app/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY --from=build /app/.venv .venv
COPY src src
COPY migrations migrations
COPY alembic.ini .
USER 10001:10001
HEALTHCHECK --interval=10s --timeout=4s --retries=8 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=2)"
CMD ["python","-m","finjournal"]

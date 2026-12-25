# syntax=docker/dockerfile:1
# Multi-stage build: dependencies are resolved with uv in a build stage; the runtime stage gets only the virtual
# environment and the code, runs as a non-root user and has a health check.

ARG PYTHON=3.13

# ---- build stage ----------------------------------------------------------------------------------------------
FROM python:${PYTHON}-slim-trixie AS build
COPY --from=ghcr.io/astral-sh/uv:0.13.10 /uv /uvx /bin/
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
# 1) dependencies only: this layer is cached until pyproject.toml or uv.lock change
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    uv sync --locked --no-dev --no-install-project
# 2) then the code
COPY app ./app

# ---- runtime stage --------------------------------------------------------------------------------------------
FROM python:${PYTHON}-slim-trixie AS runtime
LABEL org.opencontainers.image.title="summary-jobs" \
      org.opencontainers.image.source="https://github.com/paddymaddy/summary-jobs" \
      org.opencontainers.image.vendor="PaddyMaddy"
ENV PATH="/app/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN groupadd --system --gid 10001 app && useradd --system --uid 10001 --gid app --no-create-home app
WORKDIR /app
COPY --from=build --chown=app:app /app /app
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD ["python", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2).status == 200 else 1)"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]

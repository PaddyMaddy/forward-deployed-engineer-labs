# syntax=docker/dockerfile:1
FROM python:3.13-slim AS build
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
WORKDIR /app
COPY requirements.txt .
RUN uv venv /venv && VIRTUAL_ENV=/venv uv pip install --no-cache -r requirements.txt

FROM python:3.13-slim
RUN useradd --uid 10001 --create-home app
WORKDIR /app
COPY --from=build /venv /venv
COPY claims_api ./claims_api
COPY intake ./intake
COPY mcp_server ./mcp_server
COPY integrations ./integrations
COPY facade ./facade
COPY legacy ./legacy
COPY new_service ./new_service
COPY config ./config
COPY data/policies ./data/policies
ENV PATH="/venv/bin:$PATH" PYTHONUNBUFFERED=1 AUTH_MODE=entra
USER 10001
EXPOSE 8000
CMD ["uvicorn", "claims_api.app:app", "--host", "0.0.0.0", "--port", "8000"]

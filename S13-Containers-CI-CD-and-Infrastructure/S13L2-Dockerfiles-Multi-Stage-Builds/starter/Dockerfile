# Works, but: 1.6 GB image, runs as root, rebuilds every layer on any change, ships tests, .git and maybe .env
FROM python:latest
WORKDIR /app
COPY . .
RUN pip install fastapi uvicorn
EXPOSE 8000
CMD uvicorn app.main:app --host 0.0.0.0 --port 8000

FROM python:3.13-slim
# Build from the project folder (the help articles sit beside backend/): docker build -f backend/Dockerfile .
WORKDIR /srv/backend
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/app ./app
COPY data /srv/data
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
USER 1000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

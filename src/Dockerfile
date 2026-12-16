# Dockerfile for Property & Casualty Insurance Web App
FROM python:3.11-slim

WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir fastapi uvicorn pydantic pytest

USER 1001
EXPOSE 8000

HEALTHCHECK CMD curl --fail http://localhost:8000/health/live || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

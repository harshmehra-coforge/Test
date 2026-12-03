# Dockerfile for Commercial Fleet Insurance App
FROM python:3.11-slim
WORKDIR /app
COPY backend/ ./backend/
COPY frontend/ ./frontend/
COPY .env.example ./
COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
EXPOSE 8000
CMD ["python", "backend/main.py"]

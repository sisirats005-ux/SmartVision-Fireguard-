FROM python:3.11-slim
WORKDIR /app
COPY SmartVision-FireGuard-main/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY SmartVision-FireGuard-main/ .
ENV PYTHONUNBUFFERED=1 PORT=8000 MALLOC_ARENA_MAX=2
CMD gunicorn --bind 0.0.0.0:$PORT --worker-class gthread --workers 1 --threads 48 --timeout 300 app:app

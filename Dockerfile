FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY SmartVision-FireGuard-main/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY SmartVision-FireGuard-main/ .
ENV PYTHONUNBUFFERED=1 PORT=8000
CMD gunicorn --bind 0.0.0.0:$PORT --worker-class gthread --workers 1 --threads 24 --timeout 300 app:app

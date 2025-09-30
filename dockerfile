# Dockerfile
FROM python:3.11-slim

# системные зависимости по минимуму
RUN apt-get update && apt-get install -y --no-install-recommends \
    netcat-traditional \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# быстрее кэшируется: сначала зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# копируем проект
COPY . .

# переменные по умолчанию (перепишем в compose)
ENV PORT=8000
ENV DB_URL=postgresql+psycopg2://postgres:postgres@db:5432/budget

# скрипт запуска: ждём БД, накатываем миграции, стартуем API
CMD ./entrypoint.sh

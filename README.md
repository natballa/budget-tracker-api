# Budget Tracker API

A simple backend service to track expenses.  
Built with **FastAPI**, **SQLAlchemy 2**, **Alembic**, **PostgreSQL**, **Docker Compose**, and **Pytest**.

## Features
- CRUD for expenses (create, read, update, delete)
- Filtering by category and date range
- Pagination with total count
- Database migrations with Alembic
- Dockerized (Postgres + API)
- Basic test suite (Pytest)

## Quick start
```bash
# clone repo
git clone https://github.com/<username>/budget-tracker-api.git
cd budget-tracker-api

# copy env file
cp .env.example .env

# run with Docker
docker compose up -d --build

# check health
curl http://127.0.0.1:8001/health
```
## Endpoints
- GET /health – health check
- POST /expenses – create expense
- GET /expenses – list expenses with filters & pagination
- GET /expenses/{id} – get expense by id
- PATCH /expenses/{id} – update expense
- DELETE /expenses/{id} – delete expense
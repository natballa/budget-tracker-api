# tests/test_expenses_filters.py
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, delete
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from sqlalchemy.pool import StaticPool
import database                # <— импортируем модуль целиком
import main                    # <— и модуль с приложением
from database import Base
from models import Expenses
from main import app

engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)

app.dependency_overrides.clear()

def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[database.get_db] = override_get_db   # если Depends(database.get_db)
app.dependency_overrides[main.get_db] = override_get_db

client = TestClient(app)

# ---
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
def _seed_expenses(db):
    now = datetime.now(timezone.utc).replace(microsecond=0)

    rows = [
        Expenses(amount=Decimal("10.00"), category="coffee",    description="flat",  date=now - timedelta(days=2)),
        Expenses(amount=Decimal("20.00"), category="coffee",    description="latte", date=now - timedelta(days=1)),
        Expenses(amount=Decimal("30.00"), category="groceries", description="milk",  date=now),
        Expenses(amount=Decimal("40.00"), category="groceries", description="bread", date=now),
        Expenses(amount=Decimal("50.00"), category="taxi",      description="ride",  date=now),
    ]
    db.add_all(rows)
    db.commit()

# --- tests
def test_filter_by_category_and_date_range():
    # preparing


    db = TestingSession()
    db.execute(delete(Expenses))  # очистили таблицу, не трогая схему/соединение
    db.commit()
    _seed_expenses(db)  # засеяли 5 записей
    db.close()

    # coffee only
    today = datetime.now(timezone.utc).date()
    date_from = (today - timedelta(days=2)).isoformat()     # включительно
    date_to   = today.isoformat()

    r = client.get(f"/expenses?category=coffee&date_from={date_from}&date_to={date_to}&page=1&page_size=10")
    assert r.status_code == 200
    data = r.json()
    # 2 records expected
    assert data["total"] == 2
    assert all(item["category"] == "coffee" for item in data["items"])
    # даты в ISO
    assert all("T" in item["date"] for item in data["items"])

def test_pagination_pages_and_total():
    # reinit
    db = TestingSession()
    db.execute(delete(Expenses))  # очистка
    db.commit()
    _seed_expenses(db)  # вставляем 5 строк
    assert db.query(Expenses).count() == 5
    db.close()

    r1 = client.get("/expenses?page=1&page_size=2")
    r2 = client.get("/expenses?page=2&page_size=2")
    r3 = client.get("/expenses?page=3&page_size=2")

    assert r1.status_code == r2.status_code == r3.status_code == 200
    d1, d2, d3 = r1.json(), r2.json(), r3.json()
    print(d1)
    print(db.query(Expenses).count())
    assert d1["total"] == 5
    assert d1["pages"] == 3
    assert len(d1["items"]) == 2
    assert len(d2["items"]) == 2
    assert len(d3["items"]) == 1

def test_empty_result_still_has_total_and_pages():
    # empty result
    r = client.get("/expenses?category=nonexistent&page=1&page_size=5")
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 0
    assert body["pages"] == 0
    assert body["items"] == []

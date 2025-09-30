# tests/test_expenses_api.py
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base, get_db
from main import app
from datetime import datetime, timezone
from decimal import Decimal

# in memory DB


from sqlalchemy.pool import StaticPool

engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,          # <-- ВАЖНО
)
TestingSession = sessionmaker(bind=engine)
Base.metadata.create_all(engine)

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

app.dependency_overrides.clear()
def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()
app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def test_expenses_crud_flow():
    # create
    payload = {"amount": "10.00", "category": "coffee", "description": "latte",
               "date": datetime.now(timezone.utc).isoformat()}
    r = client.post("/expenses", json=payload)
    assert r.status_code == 201
    exp_id = r.json()["id"]

    # list (с total/pages)
    r = client.get("/expenses?page=1&page_size=10")
    assert r.status_code == 200
    body = r.json()
    assert body["total"] >= 1
    assert any(item["id"] == exp_id for item in body["items"])

    # get by id
    r = client.get(f"/expenses/{exp_id}")
    assert r.status_code == 200
    assert r.json()["category"] == "coffee"

    # patch
    r = client.patch(f"/expenses/{exp_id}", json={"amount": "11.00"})
    assert r.status_code == 200

    # delete
    r = client.delete(f"/expenses/{exp_id}")
    assert r.status_code == 204

    # 404 after delete
    r = client.get(f"/expenses/{exp_id}")
    assert r.status_code == 404

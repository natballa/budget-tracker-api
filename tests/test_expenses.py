# tests/test_expenses.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base
from models import Expenses
from datetime import datetime, timezone
from decimal import Decimal

def test_insert_and_read_expense():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    e = Expenses(
        amount=Decimal("12.34"),
        category="test",
        date=datetime.now(timezone.utc),
    )
    session.add(e)
    session.commit()

    rows = session.query(Expenses).all()
    assert len(rows) == 1
    assert rows[0].amount == Decimal("12.34")
    assert rows[0].category == "test"
    session.close()

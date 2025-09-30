from fastapi import FastAPI, Depends
from pydantic import BaseModel, condecimal
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from database import get_db
from models import Expenses
from fastapi import HTTPException
from sqlalchemy import select
from fastapi import Query
from typing import Optional
from datetime import datetime, timezone
from sqlalchemy import func


app = FastAPI()



def _ensure_utc(dt: datetime | None) -> datetime:
    if dt is None:
        return datetime.now(timezone.utc)
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)

@app.get("/health")
def health():
    return {"status": "ok"}



@app.get("/expenses")
def list_expenses(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1, description="Page number, start with 1"),
    page_size: int = Query(20, ge=1, le=200, description="Page size"),
    date_from: Optional[str] = Query(None, description="ISO date, fi. 2025-09-01"),
    date_to: Optional[str] = Query(None, description="ISO date, fi. 2025-09-30"),
    category: Optional[str] = Query(None),
):
    q = db.query(Expenses)

    # filter by category
    if category:
        q = q.filter(Expenses.category == category)

    # convert -> datetime (UTC)
    def _to_utc(s: str) -> datetime:
        dt = datetime.fromisoformat(s)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)

    if date_from:
        q = q.filter(Expenses.date >= _to_utc(date_from))
    if date_to:
        q = q.filter(Expenses.date <= _to_utc(date_to))

    # count total lines

    total = db.execute(
        select(func.count()).select_from(q.order_by(None).subquery())
    ).scalar_one()

    # count shift
    offset = (page - 1) * page_size

    # sorted
    rows = q.order_by(Expenses.date.desc()).limit(page_size).offset(offset).all()

    items = [
        {
            "id": r.id,
            "amount": str(r.amount),
            "category": r.category,
            "description": r.description,
            "date": r.date.isoformat() if r.date else None,
        } for r in rows
    ]

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size  # округление вверх
    }

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



class ExpenseIn(BaseModel):
    amount: condecimal(max_digits=12, decimal_places=2)  #  = Decimal
    category: str
    description: str | None = None
    date: datetime | None = None  #  (UTC)



@app.post("/expenses", status_code=201)
def create_expense(payload: ExpenseIn, db: Session = Depends(get_db)):
    when = _ensure_utc(payload.date) or datetime.now(timezone.utc)
    row = Expenses(
        amount=payload.amount,
        category=payload.category,
        description=payload.description,
        date=when,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id}

@app.get("/expenses/{id}")
def get_expense_by_id(id: int, db: Session = Depends(get_db)):
    row = db.get(Expenses, id)
    if not row:
        raise HTTPException(status_code=404, detail="expense not found")
    return {
        "id": row.id,
        "amount": str(row.amount),
        "category": row.category,
        "description": row.description,
        "date": row.date.isoformat() if row.date else None,
    }

@app.delete("/expenses/{id}", status_code=204)
def delete_expense(id: int, db: Session = Depends(get_db)):
    row = db.get(Expenses, id)
    if not row:
        raise HTTPException(status_code=404, detail="expense not found")
    db.delete(row)
    db.commit()
    # 204 No Content



class ExpensePatch(BaseModel):
    amount: condecimal(max_digits=12, decimal_places=2) | None = None
    category: str | None = None
    description: str | None = None
    date: datetime | None = None

@app.patch("/expenses/{id}")
def patch_expense(id: int, payload: ExpensePatch, db: Session = Depends(get_db)):
    row = db.get(Expenses, id)
    if not row:
        raise HTTPException(status_code=404, detail="expense not found")
    if payload.amount is not None: row.amount = payload.amount
    if payload.category is not None: row.category = payload.category
    if payload.description is not None: row.description = payload.description
    if payload.date is not None: row.date = _ensure_utc(payload.date)
    db.commit()
    db.refresh(row)
    return {"id": row.id}


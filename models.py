
from sqlalchemy import String, DateTime, Numeric, create_engine
from sqlalchemy.orm import declarative_base, Mapped, mapped_column
from datetime import datetime
from database import Base

# users
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(200), unique=True, index=True)

# expenses
from decimal import Decimal
from sqlalchemy import String, DateTime, Numeric


class Expenses(Base):
    __tablename__ = "expenses"

    id: Mapped[int] = mapped_column(primary_key=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))  # деньги = Decimal

    category: Mapped[str] = mapped_column(String(50), index=True)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, index=True)

    #date: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)



import os
# database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from fastapi import APIRouter, Depends

SQLALCHEMY_DATABASE_URL = os.getenv(
    "DB_URL",
    "postgresql+psycopg2://postgres:postgres@db:5432/budget",  # дефолт для контейнера
)

engine = create_engine(SQLALCHEMY_DATABASE_URL, future=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


import models  # noqa: F401


router = APIRouter()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

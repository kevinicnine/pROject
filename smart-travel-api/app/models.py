# app/models.py
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import (
    String, Integer, Float, Boolean, ForeignKey, Table, JSON, Column
)

class Base(DeclarativeBase):
    pass

# --- 關聯表（Many-to-many）---
spot_category = Table(
    "spot_category",
    Base.metadata,
    Column("spot_id", ForeignKey("spots.id"), primary_key=True),
    Column("category_id", ForeignKey("categories.id"), primary_key=True),
)

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(120), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))

class Category(Base):
    __tablename__ = "categories"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)

class Spot(Base):
    __tablename__ = "spots"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), index=True)
    city: Mapped[str] = mapped_column(String(50))
    rating: Mapped[float] = mapped_column(Float, default=4.2)
    vector: Mapped[dict] = mapped_column(JSON)
    price: Mapped[int] = mapped_column(Integer, default=0)
    indoor: Mapped[bool] = mapped_column(Boolean, default=False)
    categories = relationship("Category", secondary=spot_category, backref="spots")

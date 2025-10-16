from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey, UniqueConstraint, DateTime
from sqlalchemy.orm import relationship
from .db import Base
from datetime import datetime

class Poi(Base):
    __tablename__ = "poi"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(Text, nullable=False)
    lat = Column(Float)
    lng = Column(Float)
    address = Column(Text)
    city = Column(Text)
    source = Column(Text)
    source_id = Column(Text)
    rating_avg = Column(Float)
    rating_count = Column(Integer)
    opening_hours = Column(Text)
    phone = Column(Text)
    website = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

    categories = relationship("PoiCategory", back_populates="poi", cascade="all, delete-orphan")

class Category(Base):
    __tablename__ = "category"
    id = Column(Integer, primary_key=True)
    code = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)

class PoiCategory(Base):
    __tablename__ = "poi_category"
    poi_id = Column(Integer, ForeignKey("poi.id", ondelete="CASCADE"), primary_key=True)
    category_id = Column(Integer, ForeignKey("category.id", ondelete="CASCADE"), primary_key=True)
    score = Column(Float, default=1.0)

    poi = relationship("Poi", back_populates="categories")
    category = relationship("Category")

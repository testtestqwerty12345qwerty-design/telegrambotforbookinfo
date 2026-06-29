"""
Ma'lumotlar bazasi modellari.
Uchta asosiy jadval:
  - Product  -> mahsulotlar va narxlar
  - Sale     -> har bir sotuv yozuvi (hisobot uchun)
  - AdminLog -> kim qachon nima o'zgartirdi (ixtiyoriy, kuzatish uchun)
"""
from datetime import datetime
from sqlalchemy import (
    create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

from app.config import DATABASE_URL

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)
    unit = Column(String(50), default="dona")       # masalan: dona, kg, litr
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)        # o'chirilgan mahsulot ko'rsatilmaydi
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    sales = relationship("Sale", back_populates="product")


class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)      # quantity * narx (sotuv vaqtidagi narx bilan)
    sold_by_admin_id = Column(Integer, nullable=True)     # qaysi admin Telegram ID orqali kiritdi
    sold_by_name = Column(String(255), nullable=True)     # admin ismi (ko'rsatish uchun qulay)
    note = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="sales")


def init_db():
    """Jadvallarni yaratadi (agar mavjud bo'lmasa). Bot va web ishga tushganda chaqiriladi."""
    Base.metadata.create_all(bind=engine)


def get_session():
    """Har bir so'rov uchun yangi DB sessiya beradi."""
    return SessionLocal()

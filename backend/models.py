from sqlalchemy import Column, DateTime, Float, Integer, String
from database import Base
from datetime import datetime, timezone

class Product(Base):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    price = Column(Float)
    quantity = Column(String, index=True)


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    sender = Column(String, nullable=False)
    body = Column(String, nullable=False)
    dateCreated = Column("created_at", DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    phone = Column(String(20), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    diamonds = Column(Integer, default=10000)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    lottery_records = relationship("LotteryRecord", back_populates="user")

class Prize(Base):
    __tablename__ = "prizes"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    emoji = Column(String(10), default="🎁")
    description = Column(Text, nullable=True)
    probability = Column(Float, default=0.1)
    quantity = Column(Integer, default=-1)
    is_active = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    lottery_records = relationship("LotteryRecord", back_populates="prize")

class LotteryRecord(Base):
    __tablename__ = "lottery_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    prize_id = Column(Integer, ForeignKey("prizes.id"), nullable=True)
    prize_name = Column(String(100), nullable=False)
    diamonds_spent = Column(Integer, default=1000)
    diamonds_earned = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="lottery_records")
    prize = relationship("Prize", back_populates="lottery_records")

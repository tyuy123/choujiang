from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text, Enum, Numeric
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
import enum

class TransactionType(enum.Enum):
    REGISTER_BONUS = "register_bonus"
    LOTTERY_SPEND = "lottery_spend"
    LOTTERY_WIN = "lottery_win"
    PURCHASE = "purchase"
    ADMIN_GRANT = "admin_grant"
    ADMIN_DEDUCT = "admin_deduct"
    REFUND = "refund"
    COMMISSION = "commission"
    COMMISSION_WITHDRAW = "commission_withdraw"
    DAILY_CHECKIN = "daily_checkin"
    LOTTERY_COUNT_REWARD = "lottery_count_reward"

class OrderStatus(enum.Enum):
    PENDING = "pending"
    PAID = "paid"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"

class PrizeExchangeStatus(enum.Enum):
    PENDING = "pending"
    SHIPPED = "shipped"
    RECEIVED = "received"

class OperationType(enum.Enum):
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    ENABLE = "enable"
    DISABLE = "disable"
    GRANT_ADMIN = "grant_admin"
    REVOKE_ADMIN = "revoke_admin"
    GRANT_DIAMONDS = "grant_diamonds"
    DEDUCT_DIAMONDS = "deduct_diamonds"
    OTHER = "other"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    phone = Column(String(20), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    diamonds = Column(Integer, default=10000)
    lottery_count = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    is_super_admin = Column(Boolean, default=False)
    avatar = Column(String(255), nullable=True)
    nickname = Column(String(50), nullable=True)
    age = Column(Integer, nullable=True)
    gender = Column(String(10), nullable=True)
    province = Column(String(50), nullable=True)
    city = Column(String(50), nullable=True)
    district = Column(String(50), nullable=True)
    address = Column(String(255), nullable=True)
    bio = Column(Text, nullable=True)
    invite_code = Column(String(20), unique=True, index=True, nullable=True)
    inviter_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    inviter_modified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    lottery_records = relationship("LotteryRecord", back_populates="user")
    diamond_transactions = relationship("DiamondTransaction", back_populates="user")
    orders = relationship("Order", back_populates="user")
    inviter = relationship("User", remote_side=[id], backref="invitees")

class Prize(Base):
    __tablename__ = "prizes"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    emoji = Column(String(10), default="🎁")
    image = Column(Text, nullable=True)
    description = Column(Text, nullable=True)
    probability = Column(Float, default=0.1)
    quantity = Column(Integer, default=-1)
    original_quantity = Column(Integer, default=-1)
    is_active = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)
    prize_type = Column(String(50), default="normal")
    value = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    lottery_records = relationship("LotteryRecord", back_populates="prize")

class LotteryRecord(Base):
    __tablename__ = "lottery_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    lottery_type_id = Column(Integer, ForeignKey("lottery_types.id"), nullable=True)
    prize_id = Column(Integer, ForeignKey("prizes.id"), nullable=True)
    prize_name = Column(String(100), nullable=False)
    prize_emoji = Column(String(10), nullable=True)
    diamonds_spent = Column(Integer, default=1000)
    diamonds_earned = Column(Integer, default=0)
    is_exchanged = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="lottery_records")
    lottery_type = relationship("LotteryType", back_populates="lottery_records")
    prize = relationship("Prize", back_populates="lottery_records")
    exchange_order = relationship("PrizeExchangeOrder", uselist=False, back_populates="lottery_record")

class DiamondTransaction(Base):
    __tablename__ = "diamond_transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    transaction_type = Column(Enum(TransactionType), nullable=False, index=True)
    amount = Column(Integer, nullable=False)
    balance_before = Column(Integer, nullable=False)
    balance_after = Column(Integer, nullable=False)
    description = Column(String(255), nullable=True)
    related_id = Column(Integer, nullable=True)
    related_type = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    user = relationship("User", back_populates="diamond_transactions")

class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    order_no = Column(String(50), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    amount_yuan = Column(Integer, nullable=False)
    diamonds = Column(Integer, nullable=False)
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING, index=True)
    payment_method = Column(String(50), nullable=True)
    transaction_id = Column(String(100), nullable=True)
    paid_at = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="orders")

class OperationLog(Base):
    __tablename__ = "operation_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    admin_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    admin_username = Column(String(50), nullable=False)
    operation_type = Column(Enum(OperationType), nullable=False, index=True)
    target_type = Column(String(50), nullable=False)
    target_id = Column(Integer, nullable=False)
    target_name = Column(String(255), nullable=True)
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    description = Column(String(255), nullable=True)
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

class SystemConfig(Base):
    __tablename__ = "system_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    config_key = Column(String(100), unique=True, index=True, nullable=False)
    config_value = Column(Text, nullable=False)
    config_type = Column(String(20), default="string")
    description = Column(String(255), nullable=True)
    is_editable = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class LotteryType(Base):
    __tablename__ = "lottery_types"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    type_code = Column(String(50), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    cover_image = Column(String(500), nullable=True)
    cost_per_spin = Column(Integer, default=1000)
    is_active = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    lottery_records = relationship("LotteryRecord", back_populates="lottery_type")

class JackpotSetting(Base):
    __tablename__ = "jackpot_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    prize_id = Column(Integer, ForeignKey("prizes.id"), nullable=False)
    lottery_type_id = Column(Integer, ForeignKey("lottery_types.id"), nullable=True)
    
    is_used = Column(Boolean, default=False, index=True)
    used_at = Column(DateTime, nullable=True)
    
    admin_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    admin_username = Column(String(50), nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", foreign_keys=[user_id])
    prize = relationship("Prize")
    lottery_type = relationship("LotteryType")

class Commission(Base):
    __tablename__ = "commissions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=True, index=True)
    invitee_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    amount_yuan = Column(Integer, nullable=False)
    commission_rate = Column(Numeric(5, 4), nullable=False)
    commission_amount = Column(Numeric(10, 2), nullable=False)
    description = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    user = relationship("User", foreign_keys=[user_id], backref="commissions")
    invitee = relationship("User", foreign_keys=[invitee_id])
    order = relationship("Order")

class JackpotNotice(Base):
    __tablename__ = "jackpot_notices"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    username = Column(String(50), nullable=False)
    prize_id = Column(Integer, ForeignKey("prizes.id"), nullable=False)
    prize_name = Column(String(100), nullable=False)
    prize_emoji = Column(String(10), nullable=True)
    lottery_type_name = Column(String(100), nullable=True)
    is_broadcast = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    user = relationship("User")
    prize = relationship("Prize")

class DailyCheckin(Base):
    __tablename__ = "daily_checkins"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    checkin_date = Column(String(20), nullable=False, index=True)
    diamonds_reward = Column(Integer, nullable=False, default=100)
    lottery_count_reward = Column(Integer, nullable=False, default=10)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", backref="daily_checkins")

class PrizeExchangeOrder(Base):
    __tablename__ = "prize_exchange_orders"
    
    id = Column(Integer, primary_key=True, index=True)
    order_no = Column(String(50), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    lottery_record_id = Column(Integer, ForeignKey("lottery_records.id"), nullable=False, unique=True)
    
    prize_id = Column(Integer, ForeignKey("prizes.id"), nullable=True)
    prize_name = Column(String(100), nullable=False)
    prize_emoji = Column(String(10), nullable=True)
    
    receiver_name = Column(String(50), nullable=False)
    receiver_phone = Column(String(20), nullable=False)
    province = Column(String(50), nullable=False)
    city = Column(String(50), nullable=False)
    district = Column(String(50), nullable=False)
    address = Column(String(255), nullable=False)
    postal_code = Column(String(10), nullable=True)
    
    status = Column(Enum(PrizeExchangeStatus), default=PrizeExchangeStatus.PENDING, index=True)
    
    logistics_company = Column(String(100), nullable=True)
    logistics_no = Column(String(100), nullable=True)
    
    admin_note = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    shipped_at = Column(DateTime, nullable=True)
    received_at = Column(DateTime, nullable=True)
    
    user = relationship("User", backref="prize_exchange_orders")
    lottery_record = relationship("LotteryRecord", back_populates="exchange_order")
    prize = relationship("Prize")

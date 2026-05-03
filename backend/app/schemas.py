from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum as PyEnum

class TransactionType(str, PyEnum):
    REGISTER_BONUS = "register_bonus"
    LOTTERY_SPEND = "lottery_spend"
    LOTTERY_WIN = "lottery_win"
    PURCHASE = "purchase"
    ADMIN_GRANT = "admin_grant"
    ADMIN_DEDUCT = "admin_deduct"
    REFUND = "refund"
    DAILY_CHECKIN = "daily_checkin"

class OrderStatus(str, PyEnum):
    PENDING = "pending"
    PAID = "paid"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"

class PrizeExchangeStatus(str, PyEnum):
    PENDING = "pending"
    SHIPPED = "shipped"
    RECEIVED = "received"

class OperationType(str, PyEnum):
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

class UserBase(BaseModel):
    username: str = Field(..., min_length=2, max_length=50)
    phone: str = Field(..., min_length=11, max_length=11)
    
    @validator('phone')
    def validate_phone(cls, v):
        if not v.isdigit():
            raise ValueError('手机号必须为数字')
        if not v.startswith(('13', '14', '15', '17', '18', '19')):
            raise ValueError('请输入有效的手机号')
        return v

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=100)
    captcha_id: str = Field(..., description="验证码ID")
    captcha_code: str = Field(..., description="用户输入的验证码")
    invite_code: Optional[str] = Field(None, description="邀请码（选填）")

class UserLogin(BaseModel):
    username: Optional[str] = None
    phone: Optional[str] = None
    password: str = Field(..., min_length=6)
    captcha_id: str = Field(..., description="验证码ID")
    captcha_code: str = Field(..., description="用户输入的验证码")

class SendSmsCaptchaRequest(BaseModel):
    phone: str = Field(..., min_length=11, max_length=11, description="手机号")
    
    @validator('phone')
    def validate_phone(cls, v):
        if not v.isdigit():
            raise ValueError('手机号必须为数字')
        if not v.startswith(('13', '14', '15', '17', '18', '19')):
            raise ValueError('请输入有效的手机号')
        return v

class SendSmsCaptchaResponse(BaseModel):
    success: bool
    message: str
    wait_seconds: int = 0

class ResetPasswordRequest(BaseModel):
    phone: str = Field(..., min_length=11, max_length=11, description="手机号")
    sms_code: str = Field(..., min_length=6, max_length=6, description="短信验证码")
    new_password: str = Field(..., min_length=6, max_length=100, description="新密码")
    
    @validator('phone')
    def validate_phone(cls, v):
        if not v.isdigit():
            raise ValueError('手机号必须为数字')
        if not v.startswith(('13', '14', '15', '17', '18', '19')):
            raise ValueError('请输入有效的手机号')
        return v

class UserResponse(UserBase):
    id: int
    diamonds: int
    is_active: bool
    is_admin: bool
    is_super_admin: bool = False
    avatar: Optional[str] = None
    nickname: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    province: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    address: Optional[str] = None
    bio: Optional[str] = None
    invite_code: Optional[str] = None
    inviter_id: Optional[int] = None
    inviter_modified: bool = False
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class UserDetailResponse(UserResponse):
    total_spins: int = 0
    total_diamonds_spent: int = 0
    total_diamonds_earned: int = 0
    last_spin_at: Optional[datetime] = None

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=2, max_length=50)
    phone: Optional[str] = Field(None, min_length=11, max_length=11)
    diamonds: Optional[int] = None
    is_active: Optional[bool] = None
    is_admin: Optional[bool] = None
    nickname: Optional[str] = None

class ProfileUpdate(BaseModel):
    nickname: Optional[str] = Field(None, min_length=1, max_length=50)
    age: Optional[int] = Field(None, ge=1, le=150)
    gender: Optional[str] = Field(None, pattern="^(male|female|other)$")
    province: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    address: Optional[str] = Field(None, max_length=255)
    bio: Optional[str] = Field(None, max_length=500)
    avatar: Optional[str] = None

class InviterUpdate(BaseModel):
    invite_code: str = Field(..., min_length=1, max_length=20, description="邀请码")

class AdminDiamondsUpdate(BaseModel):
    amount: int = Field(..., description="变更数量，正数为增加，负数为减少")
    reason: str = Field(..., min_length=1, max_length=200, description="变更原因")

class BatchUserUpdate(BaseModel):
    user_ids: List[int] = Field(..., min_length=1)
    is_active: Optional[bool] = None
    is_admin: Optional[bool] = None

class PrizeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    emoji: str = "🎁"
    image: Optional[str] = None
    description: Optional[str] = None
    probability: float = Field(0.1, ge=0, le=1)
    quantity: int = -1
    is_active: bool = True
    sort_order: int = 0
    prize_type: str = "normal"
    value: int = 0

class PrizeCreate(PrizeBase):
    pass

class PrizeUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    emoji: Optional[str] = None
    image: Optional[str] = None
    description: Optional[str] = None
    probability: Optional[float] = Field(None, ge=0, le=1)
    quantity: Optional[int] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None
    prize_type: Optional[str] = None
    value: Optional[int] = None

class PrizeResponse(PrizeBase):
    id: int
    original_quantity: int = -1
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class PrizeStats(BaseModel):
    id: int
    name: str
    emoji: str
    total_won: int
    probability: float
    actual_probability: float

class LotteryRecordBase(BaseModel):
    pass

class LotteryRecordResponse(BaseModel):
    id: int
    user_id: int
    lottery_type_id: Optional[int] = None
    lottery_type_name: Optional[str] = None
    prize_id: Optional[int]
    prize_name: str
    prize_emoji: Optional[str] = None
    diamonds_spent: int
    diamonds_earned: int
    is_exchanged: bool = False
    created_at: datetime
    user: Optional[UserResponse] = None
    exchange_order: Optional["PrizeExchangeResponse"] = None
    
    class Config:
        from_attributes = True

class LotteryResult(BaseModel):
    success: bool
    message: str
    prize_name: Optional[str] = None
    prize_emoji: Optional[str] = None
    prize_id: Optional[int] = None
    diamonds_spent: int = 0
    diamonds_earned: int = 0
    remaining_diamonds: int = 0
    remaining_lottery_count: int = 0
    used_lottery_count: bool = False
    is_jackpot: bool = False

class BatchLotteryRequest(BaseModel):
    count: int = Field(1, ge=1, le=100, description="抽奖次数（1-100）")

class BatchLotteryPrize(BaseModel):
    index: int
    prize_name: str
    prize_emoji: str
    prize_id: int
    diamonds_earned: int
    is_jackpot: bool

class BatchLotteryResult(BaseModel):
    success: bool
    message: str
    count: int
    total_diamonds_spent: int
    total_diamonds_earned: int
    remaining_diamonds: int
    remaining_lottery_count: int = 0
    used_lottery_count: int = 0
    prizes: List[BatchLotteryPrize]
    jackpot_prizes: List[BatchLotteryPrize]

class PurchaseDiamondsRequest(BaseModel):
    amount_yuan: int = Field(..., gt=0, description="购买金额（元）")
    custom_amount: Optional[int] = Field(None, gt=0, description="自定义金额（元）")
    
    @validator('custom_amount')
    def validate_custom_amount(cls, v, values):
        if values.get('amount_yuan') == 0 and not v:
            raise ValueError('请输入购买金额')
        return v

class PurchaseDiamondsResponse(BaseModel):
    success: bool
    message: str
    amount_yuan: int
    diamonds_earned: int
    total_diamonds: int

class DiamondTransactionResponse(BaseModel):
    id: int
    user_id: int
    transaction_type: TransactionType
    amount: int
    balance_before: int
    balance_after: int
    description: Optional[str]
    related_id: Optional[int]
    related_type: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class OrderResponse(BaseModel):
    id: int
    order_no: str
    user_id: int
    username: Optional[str] = None
    amount_yuan: int
    diamonds: int
    status: OrderStatus
    payment_method: Optional[str]
    transaction_id: Optional[str]
    paid_at: Optional[datetime]
    cancelled_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class OrderStats(BaseModel):
    total_orders: int
    total_amount: int
    total_diamonds: int
    pending_orders: int
    paid_orders: int
    cancelled_orders: int

class RefundOrderRequest(BaseModel):
    reason: str = ""

class OperationLogResponse(BaseModel):
    id: int
    admin_id: int
    admin_username: str
    operation_type: OperationType
    target_type: str
    target_id: int
    target_name: Optional[str]
    old_value: Optional[str]
    new_value: Optional[str]
    description: Optional[str]
    ip_address: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class SystemConfigResponse(BaseModel):
    id: int
    config_key: str
    config_value: str
    config_type: str
    description: Optional[str]
    is_editable: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class SystemConfigUpdate(BaseModel):
    config_value: str = Field(..., min_length=1)
    
    @validator('config_value', pre=True)
    def convert_to_string(cls, v):
        if v is None:
            raise ValueError('config_value 不能为空')
        if isinstance(v, (int, float)):
            return str(v)
        return v

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class TokenData(BaseModel):
    user_id: Optional[int] = None
    username: Optional[str] = None
    is_admin: bool = False
    is_super_admin: bool = False

class PaginatedResponse(BaseModel):
    total: int
    page: int
    page_size: int
    data: List

class DailyStats(BaseModel):
    date: date
    new_users: int = 0
    total_spins: int = 0
    total_diamonds_spent: int = 0
    total_diamonds_earned: int = 0
    total_orders: int = 0
    total_amount: int = 0

class TrendStats(BaseModel):
    daily: List[DailyStats]

class LotteryStats(BaseModel):
    total_spins: int
    total_users: int
    total_diamonds_spent: int
    total_diamonds_earned: int
    prize_distribution: List[Dict[str, Any]]

class UserStats(BaseModel):
    total_users: int
    active_users: int
    disabled_users: int
    admin_users: int
    total_diamonds: int

class UserRechargeStats(BaseModel):
    user_id: int
    username: str
    phone: str
    total_orders: int
    total_amount: int
    total_diamonds: int
    first_order_at: Optional[datetime] = None
    last_order_at: Optional[datetime] = None

class RechargeOverview(BaseModel):
    total_orders: int
    total_paid_orders: int
    total_amount: int
    total_diamonds: int
    total_users: int
    avg_amount_per_user: float
    avg_amount_per_order: float

class BatchOperationResult(BaseModel):
    success: bool
    total: int
    updated: int
    failed: int
    errors: List[str] = []

class ApiResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None

class LotteryTypeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    type_code: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = None
    cover_image: Optional[str] = None
    cost_per_spin: int = Field(1000, ge=0)
    is_active: bool = True
    sort_order: int = 0

class LotteryTypeCreate(LotteryTypeBase):
    pass

class LotteryTypeUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    cover_image: Optional[str] = None
    cost_per_spin: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None

class LotteryTypeResponse(LotteryTypeBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class JackpotNoticeResponse(BaseModel):
    id: int
    user_id: int
    username: str
    prize_id: int
    prize_name: str
    prize_emoji: Optional[str] = None
    lottery_type_name: Optional[str] = None
    is_broadcast: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class JackpotNoticesResponse(BaseModel):
    notices: List[JackpotNoticeResponse]
    latest_id: Optional[int] = None

class GenderStats(BaseModel):
    male: int
    female: int
    other: int
    unknown: int

class AgeGroupStats(BaseModel):
    group: str
    count: int

class AgeStats(BaseModel):
    age_groups: List[AgeGroupStats]

class ProvinceStats(BaseModel):
    province: str
    count: int

class RegionStats(BaseModel):
    provinces: List[ProvinceStats]

class LotteryTypeStats(BaseModel):
    lottery_type_id: int
    lottery_type_name: str
    type_code: str
    count: int

class RechargeOverview(BaseModel):
    total_orders: int
    total_paid_orders: int
    total_amount: int
    total_diamonds: int
    total_users: int
    avg_amount_per_user: float
    avg_amount_per_order: float

class DashboardStats(BaseModel):
    user_stats: UserStats
    lottery_stats: Dict[str, Any]
    order_stats: OrderStats
    trend_stats: TrendStats
    gender_stats: GenderStats
    age_stats: AgeStats
    region_stats: RegionStats
    lottery_type_stats: List[LotteryTypeStats]

class PrizeExchangeCreate(BaseModel):
    lottery_record_id: int = Field(..., description="抽奖记录ID")
    receiver_name: str = Field(..., min_length=1, max_length=50, description="收货人姓名")
    receiver_phone: str = Field(..., min_length=11, max_length=11, description="收货人电话")
    province: str = Field(..., min_length=1, max_length=50, description="省份")
    city: str = Field(..., min_length=1, max_length=50, description="城市")
    district: str = Field(..., min_length=1, max_length=50, description="区县")
    address: str = Field(..., min_length=1, max_length=255, description="详细地址")
    postal_code: Optional[str] = Field(None, max_length=10, description="邮编")
    
    @validator('receiver_phone')
    def validate_phone(cls, v):
        if not v.isdigit():
            raise ValueError('手机号必须为数字')
        if not v.startswith(('13', '14', '15', '17', '18', '19')):
            raise ValueError('请输入有效的手机号')
        return v

class PrizeExchangeResponse(BaseModel):
    id: int
    order_no: str
    user_id: int
    lottery_record_id: int
    prize_id: Optional[int] = None
    prize_name: str
    prize_emoji: Optional[str] = None
    receiver_name: str
    receiver_phone: str
    province: str
    city: str
    district: str
    address: str
    postal_code: Optional[str] = None
    status: PrizeExchangeStatus
    logistics_company: Optional[str] = None
    logistics_no: Optional[str] = None
    admin_note: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    shipped_at: Optional[datetime] = None
    received_at: Optional[datetime] = None
    username: Optional[str] = None
    
    class Config:
        from_attributes = True

class PrizeExchangeUpdate(BaseModel):
    logistics_company: Optional[str] = Field(None, max_length=100, description="物流公司")
    logistics_no: Optional[str] = Field(None, max_length=100, description="物流单号")
    admin_note: Optional[str] = Field(None, description="管理员备注")
    status: Optional[PrizeExchangeStatus] = Field(None, description="订单状态")

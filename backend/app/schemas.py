from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
from typing import List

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

class UserLogin(BaseModel):
    username: Optional[str] = None
    phone: Optional[str] = None
    password: str = Field(..., min_length=6)

class UserResponse(UserBase):
    id: int
    points: int
    is_active: bool
    is_admin: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=2, max_length=50)
    phone: Optional[str] = Field(None, min_length=11, max_length=11)
    points: Optional[int] = None
    is_active: Optional[bool] = None
    is_admin: Optional[bool] = None

class PrizeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    emoji: str = "🎁"
    description: Optional[str] = None
    probability: float = Field(0.1, ge=0, le=1)
    quantity: int = -1
    is_active: bool = True
    sort_order: int = 0

class PrizeCreate(PrizeBase):
    pass

class PrizeUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    emoji: Optional[str] = None
    description: Optional[str] = None
    probability: Optional[float] = Field(None, ge=0, le=1)
    quantity: Optional[int] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None

class PrizeResponse(PrizeBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class LotteryRecordBase(BaseModel):
    pass

class LotteryRecordResponse(BaseModel):
    id: int
    user_id: int
    prize_id: Optional[int]
    prize_name: str
    points_spent: int
    points_earned: int
    created_at: datetime
    user: Optional[UserResponse] = None
    
    class Config:
        from_attributes = True

class LotteryResult(BaseModel):
    success: bool
    message: str
    prize_name: Optional[str] = None
    prize_emoji: Optional[str] = None
    prize_id: Optional[int] = None
    points_spent: int = 0
    points_earned: int = 0
    remaining_points: int = 0

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class TokenData(BaseModel):
    user_id: Optional[int] = None
    username: Optional[str] = None
    is_admin: bool = False

class PaginatedResponse(BaseModel):
    total: int
    page: int
    page_size: int
    data: List

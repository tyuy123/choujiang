from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from datetime import timedelta
import io
from app.database import get_db
from app.models import User
from app.schemas import (
    UserCreate, UserLogin, UserResponse, Token,
    SendSmsCaptchaRequest, SendSmsCaptchaResponse, ResetPasswordRequest
)
from app.auth import verify_password, get_password_hash, create_access_token, get_current_user
from app.config import settings
from app.captcha_service import captcha_service
from app.sms_captcha_service import sms_captcha_service
from app.invite_service import invite_code_service

router = APIRouter(prefix="/auth", tags=["认证"])

@router.get("/captcha", summary="获取图形验证码")
def get_captcha():
    captcha_id, captcha_code = captcha_service.create_captcha()
    image_bytes = captcha_service.generate_captcha_image(captcha_code)
    
    return StreamingResponse(
        io.BytesIO(image_bytes),
        media_type="image/png",
        headers={
            "X-Captcha-Id": captcha_id,
            "Access-Control-Expose-Headers": "X-Captcha-Id"
        }
    )

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    if not captcha_service.verify_captcha(user_data.captcha_id, user_data.captcha_code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="验证码错误或已过期"
        )
    
    existing_user = db.query(User).filter(
        (User.username == user_data.username) | (User.phone == user_data.phone)
    ).first()
    
    if existing_user:
        if existing_user.username == user_data.username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="手机号已被注册"
            )
    
    inviter = None
    if user_data.invite_code:
        inviter = invite_code_service.get_inviter_by_code(db, user_data.invite_code)
        if not inviter:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邀请码无效"
            )
    
    new_user = User(
        username=user_data.username,
        phone=user_data.phone,
        password_hash=get_password_hash(user_data.password),
        diamonds=10000,
        is_active=True,
        is_admin=False,
        inviter_id=inviter.id if inviter else None
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    invite_code_service.get_or_create_code(db, new_user)
    db.refresh(new_user)
    
    return new_user

@router.post("/login", response_model=Token)
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    if not captcha_service.verify_captcha(login_data.captcha_id, login_data.captcha_code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="验证码错误或已过期"
        )
    
    user = None
    
    if login_data.username:
        user = db.query(User).filter(User.username == login_data.username).first()
    elif login_data.phone:
        user = db.query(User).filter(User.phone == login_data.phone).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    if not verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户已被禁用"
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "user_id": user.id,
            "username": user.username,
            "is_admin": user.is_admin,
            "is_super_admin": user.is_super_admin
        },
        expires_delta=access_token_expires
    )
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.from_orm(user)
    )

@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    return current_user

@router.post("/send-sms-captcha", response_model=SendSmsCaptchaResponse, summary="发送短信验证码")
def send_sms_captcha(
    request: SendSmsCaptchaRequest,
    db: Session = Depends(get_db)
):
    phone = request.phone
    
    user = db.query(User).filter(User.phone == phone).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="该手机号未注册"
        )
    
    captcha_code, wait_seconds = sms_captcha_service.create_sms_captcha(phone)
    
    if captcha_code is None:
        return SendSmsCaptchaResponse(
            success=False,
            message=f"验证码发送频繁，请 {wait_seconds} 秒后重试",
            wait_seconds=wait_seconds
        )
    
    return SendSmsCaptchaResponse(
        success=True,
        message=f"验证码已发送（测试环境：{captcha_code}，万能验证码：111111）",
        wait_seconds=0
    )

@router.post("/reset-password", summary="重置密码")
def reset_password(
    request: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    phone = request.phone
    sms_code = request.sms_code
    new_password = request.new_password
    
    if not sms_captcha_service.verify_sms_captcha(phone, sms_code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="短信验证码错误或已过期"
        )
    
    user = db.query(User).filter(User.phone == phone).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="该手机号未注册"
        )
    
    user.password_hash = get_password_hash(new_password)
    db.commit()
    
    sms_captcha_service.remove_captcha(phone)
    
    return {
        "success": True,
        "message": "密码重置成功"
    }

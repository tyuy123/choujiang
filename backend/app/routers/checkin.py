from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.models import User, DailyCheckin, DiamondTransaction, TransactionType, SystemConfig
from app.schemas import ApiResponse
from app.auth import get_current_user

router = APIRouter(prefix="/checkin", tags=["签到"])

DEFAULT_CHECKIN_DIAMONDS = 100
DEFAULT_CHECKIN_LOTTERY_COUNT = 10

def get_checkin_config(db: Session):
    diamonds_reward = DEFAULT_CHECKIN_DIAMONDS
    lottery_count_reward = DEFAULT_CHECKIN_LOTTERY_COUNT
    
    diamonds_config = db.query(SystemConfig).filter(
        SystemConfig.config_key == "checkin.diamonds_reward"
    ).first()
    if diamonds_config:
        try:
            diamonds_reward = int(diamonds_config.config_value)
        except (ValueError, TypeError):
            pass
    
    lottery_config = db.query(SystemConfig).filter(
        SystemConfig.config_key == "checkin.lottery_count_reward"
    ).first()
    if lottery_config:
        try:
            lottery_count_reward = int(lottery_config.config_value)
        except (ValueError, TypeError):
            pass
    
    return diamonds_reward, lottery_count_reward

def get_today_date_str() -> str:
    return datetime.utcnow().strftime("%Y-%m-%d")

@router.get("/config")
def get_checkin_config_public(
    db: Session = Depends(get_db)
):
    diamonds_reward, lottery_count_reward = get_checkin_config(db)
    
    return {
        "success": True,
        "data": {
            "diamonds_reward": diamonds_reward,
            "lottery_count_reward": lottery_count_reward
        }
    }

@router.get("/status")
def get_checkin_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    today = get_today_date_str()
    existing_checkin = db.query(DailyCheckin).filter(
        DailyCheckin.user_id == current_user.id,
        DailyCheckin.checkin_date == today
    ).first()
    
    diamonds_reward, lottery_count_reward = get_checkin_config(db)
    
    return {
        "success": True,
        "data": {
            "has_checked_in_today": existing_checkin is not None,
            "checkin_date": today,
            "diamonds_reward": diamonds_reward,
            "lottery_count_reward": lottery_count_reward,
            "current_lottery_count": current_user.lottery_count
        }
    }

@router.post("")
def do_checkin(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    today = get_today_date_str()
    
    existing_checkin = db.query(DailyCheckin).filter(
        DailyCheckin.user_id == current_user.id,
        DailyCheckin.checkin_date == today
    ).first()
    
    if existing_checkin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="今日已签到"
        )
    
    diamonds_reward, lottery_count_reward = get_checkin_config(db)
    
    balance_before = current_user.diamonds
    balance_after = balance_before + diamonds_reward
    
    lottery_count_before = current_user.lottery_count
    lottery_count_after = lottery_count_before + lottery_count_reward
    
    checkin = DailyCheckin(
        user_id=current_user.id,
        checkin_date=today,
        diamonds_reward=diamonds_reward,
        lottery_count_reward=lottery_count_reward
    )
    db.add(checkin)
    db.flush()
    
    current_user.diamonds = balance_after
    current_user.lottery_count = lottery_count_after
    
    transaction = DiamondTransaction(
        user_id=current_user.id,
        transaction_type=TransactionType.DAILY_CHECKIN,
        amount=diamonds_reward,
        balance_before=balance_before,
        balance_after=balance_after,
        description=f"每日签到奖励: +{diamonds_reward}钻石",
        related_id=checkin.id,
        related_type="daily_checkin"
    )
    db.add(transaction)
    
    db.commit()
    db.refresh(current_user)
    db.refresh(checkin)
    
    return {
        "success": True,
        "message": f"恭喜！签到成功，获得 {diamonds_reward} 钻石和 {lottery_count_reward} 次抽奖机会",
        "data": {
            "checkin_id": checkin.id,
            "checkin_date": today,
            "diamonds_reward": diamonds_reward,
            "lottery_count_reward": lottery_count_reward,
            "new_diamonds_balance": current_user.diamonds,
            "new_lottery_count": current_user.lottery_count
        }
    }

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.models import User, DailyCheckin, DiamondTransaction, TransactionType
from app.schemas import ApiResponse
from app.auth import get_current_user

router = APIRouter(prefix="/checkin", tags=["签到"])

DAILY_CHECKIN_DIAMONDS = 100

def get_today_date_str() -> str:
    return datetime.utcnow().strftime("%Y-%m-%d")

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
    
    return {
        "success": True,
        "data": {
            "has_checked_in_today": existing_checkin is not None,
            "checkin_date": today,
            "diamonds_reward": DAILY_CHECKIN_DIAMONDS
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
    
    balance_before = current_user.diamonds
    balance_after = balance_before + DAILY_CHECKIN_DIAMONDS
    
    checkin = DailyCheckin(
        user_id=current_user.id,
        checkin_date=today,
        diamonds_reward=DAILY_CHECKIN_DIAMONDS
    )
    db.add(checkin)
    db.flush()
    
    current_user.diamonds = balance_after
    
    transaction = DiamondTransaction(
        user_id=current_user.id,
        transaction_type=TransactionType.DAILY_CHECKIN,
        amount=DAILY_CHECKIN_DIAMONDS,
        balance_before=balance_before,
        balance_after=balance_after,
        description=f"每日签到奖励: +{DAILY_CHECKIN_DIAMONDS}钻石",
        related_id=checkin.id,
        related_type="daily_checkin"
    )
    db.add(transaction)
    
    db.commit()
    db.refresh(current_user)
    db.refresh(checkin)
    
    return {
        "success": True,
        "message": f"恭喜！签到成功，获得 {DAILY_CHECKIN_DIAMONDS} 钻石",
        "data": {
            "checkin_id": checkin.id,
            "checkin_date": today,
            "diamonds_reward": DAILY_CHECKIN_DIAMONDS,
            "new_balance": current_user.diamonds
        }
    }

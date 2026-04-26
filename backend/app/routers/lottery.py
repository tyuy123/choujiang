from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List
import random
from app.database import get_db
from app.models import User, Prize, LotteryRecord
from app.schemas import LotteryResult, LotteryRecordResponse, PaginatedResponse, PurchaseDiamondsRequest, PurchaseDiamondsResponse
from app.auth import get_current_user, get_current_admin_user

router = APIRouter(prefix="/lottery", tags=["抽奖"])

SPIN_COST = 1000
DIAMONDS_PRIZE_NAME = "1000钻石"
DIAMONDS_PRIZE_VALUE = 1000
DIAMONDS_PER_YUAN = 100

@router.post("/spin", response_model=LotteryResult)
def spin_lottery(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.diamonds < SPIN_COST:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="钻石不足，无法抽奖"
        )
    
    active_prizes = db.query(Prize).filter(
        Prize.is_active == True
    ).order_by(Prize.sort_order.asc(), Prize.id.asc()).all()
    
    if not active_prizes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="暂无可用奖品"
        )
    
    current_user.diamonds -= SPIN_COST
    
    total_probability = sum(p.probability for p in active_prizes)
    random_value = random.random() * total_probability
    
    selected_prize = None
    cumulative = 0
    for prize in active_prizes:
        cumulative += prize.probability
        if random_value <= cumulative:
            selected_prize = prize
            break
    
    if not selected_prize:
        selected_prize = active_prizes[-1]
    
    diamonds_earned = 0
    if selected_prize.name == DIAMONDS_PRIZE_NAME:
        diamonds_earned = DIAMONDS_PRIZE_VALUE
        current_user.diamonds += diamonds_earned
    
    lottery_record = LotteryRecord(
        user_id=current_user.id,
        prize_id=selected_prize.id,
        prize_name=selected_prize.name,
        diamonds_spent=SPIN_COST,
        diamonds_earned=diamonds_earned
    )
    db.add(lottery_record)
    
    db.commit()
    db.refresh(current_user)
    
    return LotteryResult(
        success=True,
        message=f"恭喜获得 {selected_prize.name}！",
        prize_name=selected_prize.name,
        prize_emoji=selected_prize.emoji,
        prize_id=selected_prize.id,
        diamonds_spent=SPIN_COST,
        diamonds_earned=diamonds_earned,
        remaining_diamonds=current_user.diamonds
    )

@router.post("/purchase-diamonds", response_model=PurchaseDiamondsResponse)
def purchase_diamonds(
    data: PurchaseDiamondsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    amount_yuan = data.amount_yuan
    
    if amount_yuan <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="购买金额必须大于0"
        )
    
    diamonds_earned = amount_yuan * DIAMONDS_PER_YUAN
    
    current_user.diamonds += diamonds_earned
    db.commit()
    db.refresh(current_user)
    
    return PurchaseDiamondsResponse(
        success=True,
        message=f"成功购买 {diamonds_earned} 钻石！",
        amount_yuan=amount_yuan,
        diamonds_earned=diamonds_earned,
        total_diamonds=current_user.diamonds
    )

@router.get("/history", response_model=PaginatedResponse)
def get_my_lottery_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(LotteryRecord).filter(
        LotteryRecord.user_id == current_user.id
    )
    
    total = query.count()
    
    records = query.order_by(
        LotteryRecord.created_at.desc()
    ).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    return PaginatedResponse(
        total=total,
        page=page,
        page_size=page_size,
        data=[LotteryRecordResponse.from_orm(record) for record in records]
    )

@router.get("/records", response_model=PaginatedResponse)
def get_all_lottery_records(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    user_id: Optional[int] = None,
    prize_id: Optional[int] = None,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    query = db.query(LotteryRecord)
    
    if user_id:
        query = query.filter(LotteryRecord.user_id == user_id)
    if prize_id:
        query = query.filter(LotteryRecord.prize_id == prize_id)
    
    total = query.count()
    
    records = query.order_by(
        LotteryRecord.created_at.desc()
    ).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    return PaginatedResponse(
        total=total,
        page=page,
        page_size=page_size,
        data=[LotteryRecordResponse.from_orm(record) for record in records]
    )

@router.get("/stats")
def get_lottery_stats(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    total_spins = db.query(LotteryRecord).count()
    total_users = db.query(User).filter(User.is_active == True).count()
    total_diamonds_spent = db.query(
        func.sum(LotteryRecord.diamonds_spent)
    ).scalar() or 0
    total_diamonds_earned = db.query(
        func.sum(LotteryRecord.diamonds_earned)
    ).scalar() or 0
    
    prize_stats = db.query(
        LotteryRecord.prize_name,
        func.count(LotteryRecord.id).label('count')
    ).group_by(LotteryRecord.prize_name).order_by(
        func.count(LotteryRecord.id).desc()
    ).all()
    
    return {
        "total_spins": total_spins,
        "total_users": total_users,
        "total_diamonds_spent": total_diamonds_spent,
        "total_diamonds_earned": total_diamonds_earned,
        "prize_distribution": [
            {"prize_name": stat[0], "count": stat[1]}
            for stat in prize_stats
        ]
    }

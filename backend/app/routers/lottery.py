from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from typing import Optional, List, Dict
import random
from datetime import datetime, timedelta
from pydantic import BaseModel, Field
from app.database import get_db
from app.models import User, Prize, LotteryRecord, DiamondTransaction, SystemConfig, Order, LotteryType, OperationLog, JackpotSetting, JackpotNotice, PrizeExchangeOrder
from app.models import TransactionType, OrderStatus, OperationType
from app.schemas import (
    LotteryResult, LotteryRecordResponse, PaginatedResponse, 
    PurchaseDiamondsRequest, PurchaseDiamondsResponse,
    BatchLotteryRequest, BatchLotteryResult, BatchLotteryPrize
)
from app.auth import get_current_user, get_current_admin_user
from app.invite_service import invite_code_service

router = APIRouter(prefix="/lottery", tags=["抽奖"])

SPIN_COST = 1000
DIAMONDS_PRIZE_NAME = "1000钻石"
DIAMONDS_PRIZE_VALUE = 1000
DIAMONDS_PER_YUAN = 100

JACKPOT_PRIZES = ["苹果手机", "华为手机", "苹果笔记本电脑", "1000元现金"]

def get_config_value(db: Session, key: str, default: str) -> str:
    config = db.query(SystemConfig).filter(SystemConfig.config_key == key).first()
    return config.config_value if config else default

def get_lottery_type(db: Session, type_id: Optional[int] = None) -> Optional[LotteryType]:
    if type_id:
        return db.query(LotteryType).filter(
            LotteryType.id == type_id,
            LotteryType.is_active == True
        ).first()
    return None

def get_spin_cost(db: Session, lottery_type: Optional[LotteryType] = None) -> int:
    if lottery_type:
        return lottery_type.cost_per_spin
    return int(get_config_value(db, "lottery.cost_per_spin", str(SPIN_COST)))

def generate_order_no() -> str:
    now = datetime.now()
    timestamp = now.strftime("%Y%m%d%H%M%S")
    random_suffix = ''.join([str(random.randint(0, 9)) for _ in range(6)])
    return f"ORD{timestamp}{random_suffix}"

def is_jackpot_prize_by_name(prize_name: str) -> bool:
    return prize_name in JACKPOT_PRIZES

def is_jackpot_prize_by_value(prize_value: int, threshold: int) -> bool:
    if threshold <= 0:
        return False
    return prize_value >= threshold

def get_jackpot_threshold(db: Session) -> int:
    return int(get_config_value(db, "lottery.jackpot_threshold", "10000"))

def check_is_jackpot(db: Session, prize: Prize) -> bool:
    threshold = get_jackpot_threshold(db)
    if threshold > 0:
        return is_jackpot_prize_by_value(prize.value, threshold)
    else:
        return is_jackpot_prize_by_name(prize.name)

def get_available_prizes(db: Session) -> List[Prize]:
    active_prizes = db.query(Prize).filter(
        Prize.is_active == True
    ).order_by(Prize.sort_order.asc(), Prize.id.asc()).all()
    
    if not active_prizes:
        return []
    
    available_prizes = []
    for prize in active_prizes:
        if prize.quantity == -1 or prize.quantity > 0:
            available_prizes.append(prize)
    
    return available_prizes

def select_prize(available_prizes: List[Prize]) -> Prize:
    if not available_prizes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="所有奖品已抽完"
        )
    
    total_probability = sum(p.probability for p in available_prizes)
    random_value = random.random() * total_probability
    
    selected_prize = None
    cumulative = 0
    for prize in available_prizes:
        cumulative += prize.probability
        if random_value <= cumulative:
            selected_prize = prize
            break
    
    if not selected_prize:
        selected_prize = available_prizes[-1]
    
    return selected_prize

def get_pending_jackpot_setting(
    db: Session, 
    user_id: int, 
    lottery_type_id: Optional[int] = None
) -> Optional[JackpotSetting]:
    query = db.query(JackpotSetting).filter(
        JackpotSetting.user_id == user_id,
        JackpotSetting.is_used == False
    )
    
    pending_settings = query.order_by(JackpotSetting.created_at.asc()).all()
    
    if not pending_settings:
        return None
    
    if lottery_type_id:
        for setting in pending_settings:
            if setting.lottery_type_id is None or setting.lottery_type_id == lottery_type_id:
                return setting
        return None
    
    return pending_settings[0]

def use_jackpot_setting(
    db: Session, 
    setting: JackpotSetting
) -> Prize:
    prize = db.query(Prize).filter(
        Prize.id == setting.prize_id,
        Prize.is_active == True
    ).first()
    
    if not prize:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="指定的奖品已不存在"
        )
    
    setting.is_used = True
    setting.used_at = datetime.utcnow()
    
    return prize

@router.post("/spin", response_model=LotteryResult)
def spin_lottery(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    lottery_type_id: Optional[int] = Query(None, description="抽奖类型ID")
):
    lottery_type = get_lottery_type(db, lottery_type_id)
    spin_cost = get_spin_cost(db, lottery_type)
    
    use_lottery_count = False
    if current_user.lottery_count > 0:
        use_lottery_count = True
    else:
        if current_user.diamonds < spin_cost:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="钻石和抽奖次数都不足，无法抽奖"
            )
    
    available_prizes = get_available_prizes(db)
    if not available_prizes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="暂无可用奖品"
        )
    
    jackpot_setting = get_pending_jackpot_setting(
        db, 
        current_user.id, 
        lottery_type_id=lottery_type.id if lottery_type else None
    )
    
    is_forced_jackpot = False
    if jackpot_setting:
        selected_prize = use_jackpot_setting(db, jackpot_setting)
        is_forced_jackpot = True
    else:
        selected_prize = select_prize(available_prizes)
    
    balance_before = current_user.diamonds
    lottery_count_before = current_user.lottery_count
    
    diamonds_spent_record = spin_cost
    if use_lottery_count:
        current_user.lottery_count -= 1
        diamonds_spent_record = 0
    else:
        current_user.diamonds -= spin_cost
    
    diamonds_earned = 0
    if selected_prize.name == DIAMONDS_PRIZE_NAME:
        diamonds_earned = DIAMONDS_PRIZE_VALUE
        current_user.diamonds += diamonds_earned
    
    if selected_prize.quantity > 0:
        selected_prize.quantity -= 1
    
    if not use_lottery_count:
        spend_transaction = DiamondTransaction(
            user_id=current_user.id,
            transaction_type=TransactionType.LOTTERY_SPEND,
            amount=spin_cost,
            balance_before=balance_before,
            balance_after=current_user.diamonds,
            description=f"抽奖消耗钻石",
            related_type="lottery"
        )
        db.add(spend_transaction)
    
    if diamonds_earned > 0:
        win_transaction = DiamondTransaction(
            user_id=current_user.id,
            transaction_type=TransactionType.LOTTERY_WIN,
            amount=diamonds_earned,
            balance_before=current_user.diamonds - diamonds_earned,
            balance_after=current_user.diamonds,
            description=f"抽奖获得钻石",
            related_type="lottery"
        )
        db.add(win_transaction)
    
    record_lottery_type_id = None
    if jackpot_setting and jackpot_setting.lottery_type_id:
        record_lottery_type_id = jackpot_setting.lottery_type_id
    else:
        record_lottery_type_id = lottery_type.id if lottery_type else None
    
    lottery_record = LotteryRecord(
        user_id=current_user.id,
        lottery_type_id=record_lottery_type_id,
        prize_id=selected_prize.id,
        prize_name=selected_prize.name,
        prize_emoji=selected_prize.emoji,
        diamonds_spent=diamonds_spent_record,
        diamonds_earned=diamonds_earned
    )
    db.add(lottery_record)
    
    db.commit()
    db.refresh(current_user)
    
    is_jackpot = check_is_jackpot(db, selected_prize) or is_forced_jackpot
    
    if is_jackpot:
        jackpot_notice = JackpotNotice(
            user_id=current_user.id,
            username=current_user.username,
            prize_id=selected_prize.id,
            prize_name=selected_prize.name,
            prize_emoji=selected_prize.emoji,
            lottery_type_name=lottery_type.name if lottery_type else None,
            is_broadcast=True
        )
        db.add(jackpot_notice)
        db.commit()
    
    if use_lottery_count:
        message = f"使用免费抽奖次数，恭喜获得 {selected_prize.name}！"
    else:
        message = f"恭喜获得 {selected_prize.name}！"
    
    if is_forced_jackpot:
        message = f"🎉 恭喜中大奖！获得 {selected_prize.name}！"
    
    return LotteryResult(
        success=True,
        message=message,
        prize_name=selected_prize.name,
        prize_emoji=selected_prize.emoji,
        prize_id=selected_prize.id,
        diamonds_spent=diamonds_spent_record,
        diamonds_earned=diamonds_earned,
        remaining_diamonds=current_user.diamonds,
        remaining_lottery_count=current_user.lottery_count,
        used_lottery_count=use_lottery_count,
        is_jackpot=is_jackpot
    )

@router.post("/batch-spin", response_model=BatchLotteryResult)
def batch_spin_lottery(
    request: BatchLotteryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    lottery_type_id: Optional[int] = Query(None, description="抽奖类型ID")
):
    lottery_type = get_lottery_type(db, lottery_type_id)
    spin_cost = get_spin_cost(db, lottery_type)
    count = request.count
    
    available_lottery_count = current_user.lottery_count
    use_count = min(count, available_lottery_count)
    use_diamonds_count = count - use_count
    
    total_cost = spin_cost * use_diamonds_count
    
    if use_diamonds_count > 0 and current_user.diamonds < total_cost:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"钻石不足，需要 {total_cost} 钻石，当前仅有 {current_user.diamonds} 钻石"
        )
    
    available_prizes = get_available_prizes(db)
    if not available_prizes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="暂无可用奖品"
        )
    
    prizes: List[BatchLotteryPrize] = []
    jackpot_prizes: List[BatchLotteryPrize] = []
    total_diamonds_earned = 0
    balance_before = current_user.diamonds
    lottery_count_used = 0
    
    if use_count > 0:
        current_user.lottery_count -= use_count
    
    if use_diamonds_count > 0:
        current_user.diamonds -= total_cost
    
    for i in range(count):
        selected_prize = select_prize(available_prizes)
        
        diamonds_earned = 0
        if selected_prize.name == DIAMONDS_PRIZE_NAME:
            diamonds_earned = DIAMONDS_PRIZE_VALUE
            current_user.diamonds += diamonds_earned
            total_diamonds_earned += diamonds_earned
        
        if selected_prize.quantity > 0:
            selected_prize.quantity -= 1
        
        is_jackpot = check_is_jackpot(db, selected_prize)
        
        current_spent = 0
        if i >= use_count:
            current_spent = spin_cost
        
        prize_result = BatchLotteryPrize(
            index=i + 1,
            prize_name=selected_prize.name,
            prize_emoji=selected_prize.emoji,
            prize_id=selected_prize.id,
            diamonds_earned=diamonds_earned,
            is_jackpot=is_jackpot
        )
        prizes.append(prize_result)
        
        if is_jackpot:
            jackpot_prizes.append(prize_result)
        
        lottery_record = LotteryRecord(
            user_id=current_user.id,
            lottery_type_id=lottery_type.id if lottery_type else None,
            prize_id=selected_prize.id,
            prize_name=selected_prize.name,
            prize_emoji=selected_prize.emoji,
            diamonds_spent=current_spent,
            diamonds_earned=diamonds_earned
        )
        db.add(lottery_record)
    
    if total_cost > 0:
        spend_transaction = DiamondTransaction(
            user_id=current_user.id,
            transaction_type=TransactionType.LOTTERY_SPEND,
            amount=total_cost,
            balance_before=balance_before,
            balance_after=current_user.diamonds,
            description=f"批量抽奖消耗钻石，共 {use_diamonds_count} 次（使用 {use_count} 次免费次数）",
            related_type="lottery"
        )
        db.add(spend_transaction)
    
    if total_diamonds_earned > 0:
        win_transaction = DiamondTransaction(
            user_id=current_user.id,
            transaction_type=TransactionType.LOTTERY_WIN,
            amount=total_diamonds_earned,
            balance_before=balance_before - total_cost,
            balance_after=current_user.diamonds,
            description=f"批量抽奖获得钻石，共 {count} 次",
            related_type="lottery"
        )
        db.add(win_transaction)
    
    db.commit()
    db.refresh(current_user)
    
    if len(jackpot_prizes) > 0:
        for jackpot_prize in jackpot_prizes:
            jackpot_notice = JackpotNotice(
                user_id=current_user.id,
                username=current_user.username,
                prize_id=jackpot_prize.prize_id,
                prize_name=jackpot_prize.prize_name,
                prize_emoji=jackpot_prize.prize_emoji,
                lottery_type_name=lottery_type.name if lottery_type else None,
                is_broadcast=True
            )
            db.add(jackpot_notice)
        db.commit()
        
        jackpot_names = "、".join([p.prize_name for p in jackpot_prizes])
        if use_count > 0:
            message = f"恭喜！在 {count} 次抽奖（含 {use_count} 次免费）中获得大奖：{jackpot_names}！"
        else:
            message = f"恭喜！在 {count} 次抽奖中获得大奖：{jackpot_names}！"
    else:
        if use_count > 0:
            message = f"完成 {count} 次抽奖（含 {use_count} 次免费），获得 {len(prizes)} 份奖品！"
        else:
            message = f"完成 {count} 次抽奖，获得 {len(prizes)} 份奖品！"
    
    return BatchLotteryResult(
        success=True,
        message=message,
        count=count,
        total_diamonds_spent=total_cost,
        total_diamonds_earned=total_diamonds_earned,
        remaining_diamonds=current_user.diamonds,
        remaining_lottery_count=current_user.lottery_count,
        used_lottery_count=use_count,
        prizes=prizes,
        jackpot_prizes=jackpot_prizes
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
    
    exchange_rate = int(get_config_value(db, "diamonds.exchange_rate", str(DIAMONDS_PER_YUAN)))
    diamonds_earned = amount_yuan * exchange_rate
    
    order_no = generate_order_no()
    order = Order(
        order_no=order_no,
        user_id=current_user.id,
        amount_yuan=amount_yuan,
        diamonds=diamonds_earned,
        status=OrderStatus.PAID,
        payment_method="admin_manual",
        paid_at=datetime.utcnow()
    )
    db.add(order)
    db.flush()
    
    balance_before = current_user.diamonds
    current_user.diamonds += diamonds_earned
    
    transaction = DiamondTransaction(
        user_id=current_user.id,
        transaction_type=TransactionType.PURCHASE,
        amount=diamonds_earned,
        balance_before=balance_before,
        balance_after=current_user.diamonds,
        description=f"购买钻石: {amount_yuan}元",
        related_type="order",
        related_id=order.id
    )
    db.add(transaction)
    
    invite_code_service.process_commission(db, order)
    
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
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    query = db.query(LotteryRecord)
    
    if user_id:
        query = query.filter(LotteryRecord.user_id == user_id)
    if prize_id:
        query = query.filter(LotteryRecord.prize_id == prize_id)
    if start_date:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        query = query.filter(LotteryRecord.created_at >= start)
    if end_date:
        end = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
        query = query.filter(LotteryRecord.created_at < end)
    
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
        LotteryRecord.prize_emoji,
        func.count(LotteryRecord.id).label('count')
    ).group_by(LotteryRecord.prize_name, LotteryRecord.prize_emoji).order_by(
        func.count(LotteryRecord.id).desc()
    ).all()
    
    return {
        "total_spins": total_spins,
        "total_users": total_users,
        "total_diamonds_spent": total_diamonds_spent,
        "total_diamonds_earned": total_diamonds_earned,
        "prize_distribution": [
            {"prize_name": stat[0], "prize_emoji": stat[1] or "🎁", "count": stat[2]}
            for stat in prize_stats
        ]
    }

@router.get("/jackpot-prizes")
def get_jackpot_prizes():
    return {
        "jackpot_prizes": JACKPOT_PRIZES
    }

def build_record_response(record: LotteryRecord) -> dict:
    response = {
        "id": record.id,
        "user_id": record.user_id,
        "lottery_type_id": record.lottery_type_id,
        "lottery_type_name": record.lottery_type.name if record.lottery_type else "默认抽奖",
        "prize_id": record.prize_id,
        "prize_name": record.prize_name,
        "prize_emoji": record.prize_emoji,
        "diamonds_spent": record.diamonds_spent,
        "diamonds_earned": record.diamonds_earned,
        "is_exchanged": record.is_exchanged,
        "created_at": record.created_at,
        "user": {
            "id": record.user.id,
            "username": record.user.username,
            "phone": record.user.phone,
            "diamonds": record.user.diamonds,
            "is_active": record.user.is_active,
            "is_admin": record.user.is_admin,
            "avatar": record.user.avatar,
            "nickname": record.user.nickname,
            "created_at": record.user.created_at,
            "updated_at": record.user.updated_at
        } if record.user else None,
        "exchange_order": None
    }
    
    if record.exchange_order:
        response["exchange_order"] = {
            "id": record.exchange_order.id,
            "order_no": record.exchange_order.order_no,
            "user_id": record.exchange_order.user_id,
            "lottery_record_id": record.exchange_order.lottery_record_id,
            "prize_id": record.exchange_order.prize_id,
            "prize_name": record.exchange_order.prize_name,
            "prize_emoji": record.exchange_order.prize_emoji,
            "receiver_name": record.exchange_order.receiver_name,
            "receiver_phone": record.exchange_order.receiver_phone,
            "province": record.exchange_order.province,
            "city": record.exchange_order.city,
            "district": record.exchange_order.district,
            "address": record.exchange_order.address,
            "postal_code": record.exchange_order.postal_code,
            "status": record.exchange_order.status.value if record.exchange_order.status else "pending",
            "logistics_company": record.exchange_order.logistics_company,
            "logistics_no": record.exchange_order.logistics_no,
            "admin_note": record.exchange_order.admin_note,
            "created_at": record.exchange_order.created_at,
            "updated_at": record.exchange_order.updated_at,
            "shipped_at": record.exchange_order.shipped_at,
            "received_at": record.exchange_order.received_at,
            "username": record.exchange_order.user.username if record.exchange_order.user else None
        }
    
    return response

@router.get("/history", response_model=PaginatedResponse)
def get_my_lottery_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    count_query = db.query(LotteryRecord).filter(
        LotteryRecord.user_id == current_user.id
    )
    total = count_query.count()
    
    query = db.query(LotteryRecord).options(
        joinedload(LotteryRecord.lottery_type),
        joinedload(LotteryRecord.user),
        joinedload(LotteryRecord.exchange_order).joinedload(PrizeExchangeOrder.user)
    ).filter(
        LotteryRecord.user_id == current_user.id
    )
    
    records = query.order_by(
        LotteryRecord.created_at.desc()
    ).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    return PaginatedResponse(
        total=total,
        page=page,
        page_size=page_size,
        data=[build_record_response(record) for record in records]
    )

@router.get("/records", response_model=PaginatedResponse)
def get_all_lottery_records(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    user_id: Optional[int] = None,
    prize_id: Optional[int] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    count_query = db.query(LotteryRecord)
    
    if user_id:
        count_query = count_query.filter(LotteryRecord.user_id == user_id)
    if prize_id:
        count_query = count_query.filter(LotteryRecord.prize_id == prize_id)
    if start_date:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        count_query = count_query.filter(LotteryRecord.created_at >= start)
    if end_date:
        end = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
        count_query = count_query.filter(LotteryRecord.created_at < end)
    
    total = count_query.count()
    
    query = db.query(LotteryRecord).options(
        joinedload(LotteryRecord.lottery_type),
        joinedload(LotteryRecord.user),
        joinedload(LotteryRecord.exchange_order).joinedload(PrizeExchangeOrder.user)
    )
    
    if user_id:
        query = query.filter(LotteryRecord.user_id == user_id)
    if prize_id:
        query = query.filter(LotteryRecord.prize_id == prize_id)
    if start_date:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        query = query.filter(LotteryRecord.created_at >= start)
    if end_date:
        end = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
        query = query.filter(LotteryRecord.created_at < end)
    
    records = query.order_by(
        LotteryRecord.created_at.desc()
    ).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    return PaginatedResponse(
        total=total,
        page=page,
        page_size=page_size,
        data=[build_record_response(record) for record in records]
    )

class GrantJackpotRequest(BaseModel):
    user_id: int = Field(..., description="中奖用户ID")
    prize_id: int = Field(..., description="中奖奖品ID")
    lottery_type_id: Optional[int] = Field(None, description="抽奖类型ID")

@router.post("/admin-grant-jackpot")
def admin_grant_jackpot(
    request: GrantJackpotRequest,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    target_user = db.query(User).filter(
        User.id == request.user_id,
        User.is_active == True
    ).first()
    
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    prize = db.query(Prize).filter(
        Prize.id == request.prize_id,
        Prize.is_active == True
    ).first()
    
    if not prize:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="奖品不存在"
        )
    
    lottery_type = None
    if request.lottery_type_id:
        lottery_type = db.query(LotteryType).filter(
            LotteryType.id == request.lottery_type_id,
            LotteryType.is_active == True
        ).first()
        if not lottery_type:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="抽奖类型不存在"
            )
    
    existing_pending = db.query(JackpotSetting).filter(
        JackpotSetting.user_id == target_user.id,
        JackpotSetting.is_used == False
    ).first()
    
    if existing_pending:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该用户已有待使用的大奖设置，请先让用户抽奖使用后再设置"
        )
    
    jackpot_setting = JackpotSetting(
        user_id=target_user.id,
        prize_id=prize.id,
        lottery_type_id=lottery_type.id if lottery_type else None,
        admin_id=current_user.id,
        admin_username=current_user.username
    )
    db.add(jackpot_setting)
    
    lottery_type_name = lottery_type.name if lottery_type else "任意类型"
    
    operation_log = OperationLog(
        admin_id=current_user.id,
        admin_username=current_user.username,
        operation_type=OperationType.OTHER,
        target_type="user",
        target_id=target_user.id,
        target_name=target_user.username,
        description=f"管理员设置下次抽奖大奖：{prize.name}，抽奖类型：{lottery_type_name}"
    )
    db.add(operation_log)
    
    db.commit()
    
    return {
        "success": True,
        "message": f"已成功为用户 {target_user.username} 设置下次抽奖大奖：{prize.name}。用户下次抽奖时将中此奖品！",
        "user_id": target_user.id,
        "username": target_user.username,
        "prize_name": prize.name,
        "prize_emoji": prize.emoji,
        "lottery_type_name": lottery_type_name
    }

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc
from datetime import datetime
import uuid
from app.database import get_db
from app.models import User, LotteryRecord, Prize, PrizeExchangeOrder, PrizeExchangeStatus
from app.schemas import (
    PrizeExchangeCreate,
    PrizeExchangeResponse,
    PrizeExchangeUpdate,
    LotteryRecordResponse,
    PaginatedResponse,
    ApiResponse
)
from app.auth import get_current_user, get_current_admin_user

router = APIRouter(prefix="/prize-exchange", tags=["奖品兑换"])

def generate_order_no() -> str:
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    random_suffix = uuid.uuid4().hex[:6].upper()
    return f"PE{timestamp}{random_suffix}"

@router.get("/available-prizes")
def get_available_prizes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100)
):
    skip = (page - 1) * page_size
    
    query = db.query(LotteryRecord).filter(
        LotteryRecord.user_id == current_user.id,
        LotteryRecord.prize_id.isnot(None),
        LotteryRecord.is_exchanged == False,
        LotteryRecord.diamonds_earned == 0
    )
    
    total = query.count()
    records = query.order_by(desc(LotteryRecord.created_at)).offset(skip).limit(page_size).all()
    
    return {
        "success": True,
        "data": PaginatedResponse(
            total=total,
            page=page,
            page_size=page_size,
            data=[LotteryRecordResponse.model_validate(r) for r in records]
        )
    }

@router.post("", response_model=PrizeExchangeResponse)
def create_exchange(
    exchange_data: PrizeExchangeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    record = db.query(LotteryRecord).filter(
        LotteryRecord.id == exchange_data.lottery_record_id,
        LotteryRecord.user_id == current_user.id
    ).first()
    
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="抽奖记录不存在"
        )
    
    if record.is_exchanged:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该奖品已兑换"
        )
    
    if not record.prize_id and record.diamonds_earned > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="钻石奖励不能兑换为实物"
        )
    
    existing_order = db.query(PrizeExchangeOrder).filter(
        PrizeExchangeOrder.lottery_record_id == record.id
    ).first()
    
    if existing_order:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该奖品已提交兑换申请"
        )
    
    prize = None
    if record.prize_id:
        prize = db.query(Prize).filter(Prize.id == record.prize_id).first()
    
    order = PrizeExchangeOrder(
        order_no=generate_order_no(),
        user_id=current_user.id,
        lottery_record_id=record.id,
        prize_id=record.prize_id,
        prize_name=record.prize_name,
        prize_emoji=record.prize_emoji,
        receiver_name=exchange_data.receiver_name,
        receiver_phone=exchange_data.receiver_phone,
        province=exchange_data.province,
        city=exchange_data.city,
        district=exchange_data.district,
        address=exchange_data.address,
        postal_code=exchange_data.postal_code,
        status=PrizeExchangeStatus.PENDING
    )
    
    db.add(order)
    record.is_exchanged = True
    db.flush()
    db.commit()
    db.refresh(order)
    
    return PrizeExchangeResponse.model_validate(order)

@router.get("/my-orders")
def get_my_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    status: PrizeExchangeStatus = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100)
):
    skip = (page - 1) * page_size
    
    query = db.query(PrizeExchangeOrder).filter(
        PrizeExchangeOrder.user_id == current_user.id
    )
    
    if status:
        query = query.filter(PrizeExchangeOrder.status == status)
    
    total = query.count()
    orders = query.order_by(desc(PrizeExchangeOrder.created_at)).offset(skip).limit(page_size).all()
    
    return {
        "success": True,
        "data": PaginatedResponse(
            total=total,
            page=page,
            page_size=page_size,
            data=[PrizeExchangeResponse.model_validate(o) for o in orders]
        )
    }

@router.get("/{order_id}", response_model=PrizeExchangeResponse)
def get_order_detail(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(PrizeExchangeOrder).filter(
        PrizeExchangeOrder.id == order_id,
        PrizeExchangeOrder.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    return PrizeExchangeResponse.model_validate(order)

@router.post("/{order_id}/confirm-receipt")
def confirm_receipt(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(PrizeExchangeOrder).filter(
        PrizeExchangeOrder.id == order_id,
        PrizeExchangeOrder.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if order.status != PrizeExchangeStatus.SHIPPED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只有已发货的订单才能确认收货"
        )
    
    order.status = PrizeExchangeStatus.RECEIVED
    order.received_at = datetime.utcnow()
    db.commit()
    db.refresh(order)
    
    return {
        "success": True,
        "message": "确认收货成功",
        "data": PrizeExchangeResponse.model_validate(order)
    }

@router.get("/admin/orders", response_model=PaginatedResponse)
def admin_get_orders(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
    status: PrizeExchangeStatus = None,
    user_id: int = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100)
):
    skip = (page - 1) * page_size
    
    query = db.query(PrizeExchangeOrder).options(
        joinedload(PrizeExchangeOrder.user)
    )
    
    if status:
        query = query.filter(PrizeExchangeOrder.status == status)
    
    if user_id:
        query = query.filter(PrizeExchangeOrder.user_id == user_id)
    
    total = query.count()
    orders = query.order_by(desc(PrizeExchangeOrder.created_at)).offset(skip).limit(page_size).all()
    
    result = []
    for order in orders:
        order_dict = PrizeExchangeResponse.model_validate(order).model_dump()
        order_dict["username"] = order.user.username if order.user else None
        result.append(order_dict)
    
    return PaginatedResponse(
        total=total,
        page=page,
        page_size=page_size,
        data=result
    )

@router.put("/admin/orders/{order_id}", response_model=PrizeExchangeResponse)
def admin_update_order(
    order_id: int,
    update_data: PrizeExchangeUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    order = db.query(PrizeExchangeOrder).filter(
        PrizeExchangeOrder.id == order_id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if update_data.logistics_company is not None:
        order.logistics_company = update_data.logistics_company
    
    if update_data.logistics_no is not None:
        order.logistics_no = update_data.logistics_no
    
    if update_data.admin_note is not None:
        order.admin_note = update_data.admin_note
    
    if update_data.status is not None:
        if order.status == PrizeExchangeStatus.PENDING and update_data.status == PrizeExchangeStatus.SHIPPED:
            order.shipped_at = datetime.utcnow()
        elif order.status == PrizeExchangeStatus.SHIPPED and update_data.status == PrizeExchangeStatus.RECEIVED:
            order.received_at = datetime.utcnow()
        order.status = update_data.status
    
    db.commit()
    db.refresh(order)
    
    order_dict = PrizeExchangeResponse.model_validate(order).model_dump()
    order_dict["username"] = order.user.username if order.user else None
    
    return order_dict

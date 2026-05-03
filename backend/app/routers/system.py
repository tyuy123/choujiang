from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, or_
from typing import Optional, List
from datetime import datetime, timedelta
from app.database import get_db
from app.models import User, Prize, LotteryRecord, OperationLog, SystemConfig, DiamondTransaction, Order, LotteryType
from app.models import OperationType, OrderStatus, TransactionType
from app.schemas import (
    OperationLogResponse, SystemConfigResponse, SystemConfigUpdate,
    OrderResponse, OrderStats, DiamondTransactionResponse,
    DailyStats, TrendStats, UserStats, BatchOperationResult,
    AdminDiamondsUpdate, BatchUserUpdate, UserDetailResponse,
    PaginatedResponse, ApiResponse, UserRechargeStats, RechargeOverview,
    GenderStats, AgeStats, AgeGroupStats, RegionStats, LotteryTypeStats,
    DashboardStats, RefundOrderRequest
)
from app.auth import get_current_user, get_current_admin_user, get_current_super_admin_user

CRITICAL_CONFIGS = [
    "diamonds.exchange_rate",
    "commission.rate",
]
import json

router = APIRouter(prefix="/system", tags=["系统管理"])

@router.get("/configs", response_model=PaginatedResponse)
def get_system_configs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    query = db.query(SystemConfig)
    total = query.count()
    configs = query.order_by(SystemConfig.id.asc()).offset((page - 1) * page_size).limit(page_size).all()
    
    return PaginatedResponse(
        total=total,
        page=page,
        page_size=page_size,
        data=[SystemConfigResponse.from_orm(c) for c in configs]
    )

@router.get("/configs/{config_key}", response_model=SystemConfigResponse)
def get_config_by_key(
    config_key: str,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    config = db.query(SystemConfig).filter(SystemConfig.config_key == config_key).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="配置不存在"
        )
    return SystemConfigResponse.from_orm(config)

@router.put("/configs/{config_key}", response_model=SystemConfigResponse)
def update_system_config(
    config_key: str,
    update_data: SystemConfigUpdate,
    request: Request,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    config = db.query(SystemConfig).filter(SystemConfig.config_key == config_key).first()
    
    if not config:
        if config_key not in CRITICAL_CONFIGS:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="配置不存在"
            )
        
        if not current_user.is_super_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="该配置为系统关键配置，只有超级管理员可以创建或修改"
            )
        
        config_type = "decimal" if config_key == "commission.rate" else "string"
        description = "佣金比例（0-1之间的小数，例如0.05表示5%），只有超级管理员可以修改" if config_key == "commission.rate" else ""
        
        config = SystemConfig(
            config_key=config_key,
            config_value=update_data.config_value,
            config_type=config_type,
            description=description,
            is_editable=True
        )
        db.add(config)
        db.flush()
        
        log = OperationLog(
            admin_id=current_user.id,
            admin_username=current_user.username,
            operation_type=OperationType.CREATE,
            target_type="system_config",
            target_id=config.id,
            target_name=config_key,
            new_value=update_data.config_value,
            description=f"创建系统配置: {config_key}",
            ip_address=request.client.host if request.client else None
        )
        db.add(log)
        db.commit()
        db.refresh(config)
        
        return SystemConfigResponse.from_orm(config)
    
    if not config.is_editable:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="该配置不允许修改"
        )
    
    if config_key in CRITICAL_CONFIGS and not current_user.is_super_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="该配置为系统关键配置，只有超级管理员可以修改"
        )
    
    old_value = config.config_value
    config.config_value = update_data.config_value
    db.commit()
    db.refresh(config)
    
    log = OperationLog(
        admin_id=current_user.id,
        admin_username=current_user.username,
        operation_type=OperationType.UPDATE,
        target_type="system_config",
        target_id=config.id,
        target_name=config_key,
        old_value=old_value,
        new_value=update_data.config_value,
        description=f"修改系统配置: {config_key}",
        ip_address=request.client.host if request.client else None
    )
    db.add(log)
    db.commit()
    
    return SystemConfigResponse.from_orm(config)

@router.get("/logs", response_model=PaginatedResponse)
def get_operation_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    admin_id: Optional[int] = None,
    operation_type: Optional[str] = None,
    target_type: Optional[str] = None,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    query = db.query(OperationLog)
    
    if admin_id:
        query = query.filter(OperationLog.admin_id == admin_id)
    if operation_type:
        query = query.filter(OperationLog.operation_type == operation_type)
    if target_type:
        query = query.filter(OperationLog.target_type == target_type)
    
    total = query.count()
    logs = query.order_by(desc(OperationLog.created_at)).offset((page - 1) * page_size).limit(page_size).all()
    
    return PaginatedResponse(
        total=total,
        page=page,
        page_size=page_size,
        data=[OperationLogResponse.from_orm(log) for log in logs]
    )

@router.get("/orders", response_model=PaginatedResponse)
def get_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user_id: Optional[int] = None,
    status: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    query = db.query(Order)
    
    if user_id:
        query = query.filter(Order.user_id == user_id)
    if status:
        query = query.filter(Order.status == status)
    if start_date:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        query = query.filter(Order.created_at >= start)
    if end_date:
        end = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
        query = query.filter(Order.created_at < end)
    
    total = query.count()
    orders = query.order_by(desc(Order.created_at)).offset((page - 1) * page_size).limit(page_size).all()
    
    user_ids = [order.user_id for order in orders]
    users = db.query(User).filter(User.id.in_(user_ids)).all()
    user_map = {u.id: u.username for u in users}
    
    results = []
    for order in orders:
        order_data = OrderResponse.from_orm(order)
        order_data.username = user_map.get(order.user_id)
        results.append(order_data)
    
    return PaginatedResponse(
        total=total,
        page=page,
        page_size=page_size,
        data=results
    )

@router.get("/orders/{order_id}")
def get_order_detail(
    order_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    user = db.query(User).filter(User.id == order.user_id).first()
    
    order_data = OrderResponse.from_orm(order)
    order_data.username = user.username if user else None
    
    return {
        "success": True,
        "data": order_data
    }

@router.post("/orders/{order_id}/refund")
def refund_order(
    order_id: int,
    request: Request,
    refund_request: RefundOrderRequest = RefundOrderRequest(),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if order.status != OrderStatus.PAID:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"无法退款：订单状态为 {order.status.value}，仅支持对已支付订单进行退款"
        )
    
    user = db.query(User).filter(User.id == order.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单所属用户不存在"
        )
    
    if user.diamonds < order.diamonds:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"用户钻石余额不足，无法退款。用户当前钻石：{user.diamonds}，需要扣除：{order.diamonds}"
        )
    
    balance_before = user.diamonds
    user.diamonds -= order.diamonds
    
    refund_transaction = DiamondTransaction(
        user_id=user.id,
        transaction_type=TransactionType.REFUND,
        amount=order.diamonds,
        balance_before=balance_before,
        balance_after=user.diamonds,
        description=f"订单退款：{order.order_no}，金额：{order.amount_yuan}元，退回钻石：{order.diamonds}",
        related_type="order",
        related_id=order.id
    )
    db.add(refund_transaction)
    
    order.status = OrderStatus.REFUNDED
    order.cancelled_at = datetime.utcnow()
    
    log = OperationLog(
        admin_id=current_user.id,
        admin_username=current_user.username,
        operation_type=OperationType.OTHER,
        target_type="order",
        target_id=order.id,
        target_name=order.order_no,
        old_value=f"状态: paid, 用户钻石: {balance_before}",
        new_value=f"状态: refunded, 用户钻石: {user.diamonds}",
        description=f"订单退款，金额：{order.amount_yuan}元，退回钻石：{order.diamonds}。原因：{refund_request.reason or '无'}",
        ip_address=request.client.host if request.client else None
    )
    db.add(log)
    
    db.commit()
    
    return {
        "success": True,
        "message": "退款成功",
        "data": {
            "order_id": order.id,
            "order_no": order.order_no,
            "amount_yuan": order.amount_yuan,
            "refunded_diamonds": order.diamonds,
            "user_diamonds_before": balance_before,
            "user_diamonds_after": user.diamonds
        }
    }

def _get_order_stats_internal(
    db: Session,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    query = db.query(Order)
    
    if start_date:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        query = query.filter(Order.created_at >= start)
    if end_date:
        end = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
        query = query.filter(Order.created_at < end)
    
    total_orders = query.count()
    total_amount = query.with_entities(func.sum(Order.amount_yuan)).scalar() or 0
    total_diamonds = query.with_entities(func.sum(Order.diamonds)).scalar() or 0
    
    pending_orders = query.filter(Order.status == OrderStatus.PENDING).count()
    paid_orders = query.filter(Order.status == OrderStatus.PAID).count()
    cancelled_orders = query.filter(Order.status == OrderStatus.CANCELLED).count()
    
    return OrderStats(
        total_orders=total_orders,
        total_amount=total_amount,
        total_diamonds=total_diamonds,
        pending_orders=pending_orders,
        paid_orders=paid_orders,
        cancelled_orders=cancelled_orders
    )

@router.get("/orders/stats", response_model=OrderStats)
def get_order_stats(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    return _get_order_stats_internal(db, start_date, end_date)

@router.get("/orders/overview", response_model=RechargeOverview)
def get_recharge_overview(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    query = db.query(Order).filter(Order.status == OrderStatus.PAID)
    
    if start_date:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        query = query.filter(Order.created_at >= start)
    if end_date:
        end = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
        query = query.filter(Order.created_at < end)
    
    total_orders = query.count()
    total_amount = query.with_entities(func.sum(Order.amount_yuan)).scalar() or 0
    total_diamonds = query.with_entities(func.sum(Order.diamonds)).scalar() or 0
    
    user_count = query.with_entities(func.count(func.distinct(Order.user_id))).scalar() or 0
    
    avg_amount_per_user = total_amount / user_count if user_count > 0 else 0
    avg_amount_per_order = total_amount / total_orders if total_orders > 0 else 0
    
    return RechargeOverview(
        total_orders=total_orders,
        total_paid_orders=total_orders,
        total_amount=total_amount,
        total_diamonds=total_diamonds,
        total_users=user_count,
        avg_amount_per_user=round(avg_amount_per_user, 2),
        avg_amount_per_order=round(avg_amount_per_order, 2)
    )

@router.get("/orders/user-stats", response_model=PaginatedResponse)
def get_user_recharge_stats(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    from sqlalchemy.orm import aliased
    
    order_query = db.query(Order).filter(Order.status == OrderStatus.PAID)
    
    if start_date:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        order_query = order_query.filter(Order.created_at >= start)
    if end_date:
        end = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
        order_query = order_query.filter(Order.created_at < end)
    
    subquery = order_query.subquery()
    
    query = db.query(
        User.id,
        User.username,
        User.phone,
        func.count(subquery.c.id).label('total_orders'),
        func.coalesce(func.sum(subquery.c.amount_yuan), 0).label('total_amount'),
        func.coalesce(func.sum(subquery.c.diamonds), 0).label('total_diamonds'),
        func.min(subquery.c.created_at).label('first_order_at'),
        func.max(subquery.c.created_at).label('last_order_at')
    ).outerjoin(
        subquery, User.id == subquery.c.user_id
    ).group_by(User.id)
    
    if search:
        query = query.filter(
            or_(
                User.username.contains(search),
                User.phone.contains(search)
            )
        )
    
    total = query.count()
    
    user_stats = query.order_by(desc('total_amount')).offset((page - 1) * page_size).limit(page_size).all()
    
    results = []
    for stat in user_stats:
        results.append(UserRechargeStats(
            user_id=stat.id,
            username=stat.username,
            phone=stat.phone,
            total_orders=stat.total_orders,
            total_amount=stat.total_amount,
            total_diamonds=stat.total_diamonds,
            first_order_at=stat.first_order_at,
            last_order_at=stat.last_order_at
        ))
    
    return PaginatedResponse(
        total=total,
        page=page,
        page_size=page_size,
        data=results
    )

@router.get("/transactions", response_model=PaginatedResponse)
def get_diamond_transactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user_id: Optional[int] = None,
    transaction_type: Optional[str] = None,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    query = db.query(DiamondTransaction)
    
    if user_id:
        query = query.filter(DiamondTransaction.user_id == user_id)
    if transaction_type:
        query = query.filter(DiamondTransaction.transaction_type == transaction_type)
    
    total = query.count()
    transactions = query.order_by(desc(DiamondTransaction.created_at)).offset((page - 1) * page_size).limit(page_size).all()
    
    return PaginatedResponse(
        total=total,
        page=page,
        page_size=page_size,
        data=[DiamondTransactionResponse.from_orm(t) for t in transactions]
    )

def _get_trend_stats_internal(db: Session, days: int = 7):
    daily_stats = []
    today = datetime.now().date()
    
    for i in range(days - 1, -1, -1):
        date = today - timedelta(days=i)
        date_start = datetime.combine(date, datetime.min.time())
        date_end = date_start + timedelta(days=1)
        
        new_users = db.query(User).filter(
            User.created_at >= date_start,
            User.created_at < date_end
        ).count()
        
        total_spins = db.query(LotteryRecord).filter(
            LotteryRecord.created_at >= date_start,
            LotteryRecord.created_at < date_end
        ).count()
        
        diamonds_spent = db.query(LotteryRecord).filter(
            LotteryRecord.created_at >= date_start,
            LotteryRecord.created_at < date_end
        ).with_entities(func.sum(LotteryRecord.diamonds_spent)).scalar() or 0
        
        diamonds_earned = db.query(LotteryRecord).filter(
            LotteryRecord.created_at >= date_start,
            LotteryRecord.created_at < date_end
        ).with_entities(func.sum(LotteryRecord.diamonds_earned)).scalar() or 0
        
        total_orders = db.query(Order).filter(
            Order.created_at >= date_start,
            Order.created_at < date_end,
            Order.status == OrderStatus.PAID
        ).count()
        
        total_amount = db.query(Order).filter(
            Order.created_at >= date_start,
            Order.created_at < date_end,
            Order.status == OrderStatus.PAID
        ).with_entities(func.sum(Order.amount_yuan)).scalar() or 0
        
        daily_stats.append(DailyStats(
            date=date,
            new_users=new_users,
            total_spins=total_spins,
            total_diamonds_spent=diamonds_spent,
            total_diamonds_earned=diamonds_earned,
            total_orders=total_orders,
            total_amount=total_amount
        ))
    
    return TrendStats(daily=daily_stats)

@router.get("/stats/trend", response_model=TrendStats)
def get_trend_stats(
    days: int = Query(7, ge=1, le=30),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    return _get_trend_stats_internal(db, days)

def _get_user_stats_internal(db: Session):
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    disabled_users = db.query(User).filter(User.is_active == False).count()
    admin_users = db.query(User).filter(User.is_admin == True).count()
    total_diamonds = db.query(User).with_entities(func.sum(User.diamonds)).scalar() or 0
    
    return UserStats(
        total_users=total_users,
        active_users=active_users,
        disabled_users=disabled_users,
        admin_users=admin_users,
        total_diamonds=total_diamonds
    )

@router.get("/stats/users", response_model=UserStats)
def get_user_stats(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    return _get_user_stats_internal(db)

@router.get("/users/{user_id}/detail", response_model=UserDetailResponse)
def get_user_detail(
    user_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    total_spins = db.query(LotteryRecord).filter(LotteryRecord.user_id == user_id).count()
    total_diamonds_spent = db.query(LotteryRecord).filter(
        LotteryRecord.user_id == user_id
    ).with_entities(func.sum(LotteryRecord.diamonds_spent)).scalar() or 0
    total_diamonds_earned = db.query(LotteryRecord).filter(
        LotteryRecord.user_id == user_id
    ).with_entities(func.sum(LotteryRecord.diamonds_earned)).scalar() or 0
    
    last_record = db.query(LotteryRecord).filter(
        LotteryRecord.user_id == user_id
    ).order_by(desc(LotteryRecord.created_at)).first()
    last_spin_at = last_record.created_at if last_record else None
    
    return UserDetailResponse(
        id=user.id,
        username=user.username,
        phone=user.phone,
        diamonds=user.diamonds,
        is_active=user.is_active,
        is_admin=user.is_admin,
        avatar=user.avatar,
        nickname=user.nickname,
        created_at=user.created_at,
        updated_at=user.updated_at,
        total_spins=total_spins,
        total_diamonds_spent=total_diamonds_spent,
        total_diamonds_earned=total_diamonds_earned,
        last_spin_at=last_spin_at
    )

@router.post("/users/{user_id}/diamonds", response_model=ApiResponse)
def update_user_diamonds(
    user_id: int,
    data: AdminDiamondsUpdate,
    request: Request,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    if not current_user.is_super_admin:
        if user.is_super_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权操作超级管理员账户"
            )
        if user.is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权操作其他管理员账户"
            )
    
    if data.amount == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="变更数量不能为0"
        )
    
    balance_before = user.diamonds
    user.diamonds += data.amount
    
    if user.diamonds < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="钻石余额不足"
        )
    
    transaction_type = TransactionType.ADMIN_GRANT if data.amount > 0 else TransactionType.ADMIN_DEDUCT
    transaction = DiamondTransaction(
        user_id=user.id,
        transaction_type=transaction_type,
        amount=abs(data.amount),
        balance_before=balance_before,
        balance_after=user.diamonds,
        description=data.reason
    )
    db.add(transaction)
    
    operation_type = OperationType.GRANT_DIAMONDS if data.amount > 0 else OperationType.DEDUCT_DIAMONDS
    log = OperationLog(
        admin_id=current_user.id,
        admin_username=current_user.username,
        operation_type=operation_type,
        target_type="user",
        target_id=user.id,
        target_name=user.username,
        old_value=str(balance_before),
        new_value=str(user.diamonds),
        description=f"{data.reason}，变更数量: {data.amount}",
        ip_address=request.client.host if request.client else None
    )
    db.add(log)
    
    db.commit()
    
    return ApiResponse(
        success=True,
        message=f"钻石变更成功，当前余额: {user.diamonds}",
        data={
            "user_id": user.id,
            "username": user.username,
            "balance_before": balance_before,
            "balance_after": user.diamonds,
            "amount": data.amount
        }
    )

@router.post("/users/batch-update", response_model=BatchOperationResult)
def batch_update_users(
    data: BatchUserUpdate,
    request: Request,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    if data.is_active is None and data.is_admin is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="至少需要指定一个更新字段"
        )
    
    if data.is_admin is not None and not current_user.is_super_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有超级管理员可以修改用户的管理员状态"
        )
    
    users = db.query(User).filter(User.id.in_(data.user_ids)).all()
    user_map = {u.id: u for u in users}
    
    updated = 0
    errors = []
    
    for user_id in data.user_ids:
        if user_id not in user_map:
            errors.append(f"用户ID {user_id} 不存在")
            continue
        
        user = user_map[user_id]
        
        if not current_user.is_super_admin:
            if user.is_super_admin:
                errors.append(f"无权操作超级管理员账户 {user.username}")
                continue
            if user.is_admin:
                errors.append(f"无权操作其他管理员账户 {user.username}")
                continue
        
        old_values = {}
        new_values = {}
        
        if data.is_active is not None:
            old_values["is_active"] = user.is_active
            new_values["is_active"] = data.is_active
            user.is_active = data.is_active
        
        if data.is_admin is not None:
            if user.id == current_user.id:
                errors.append(f"不能修改自己的管理员状态")
                continue
            if user.is_super_admin:
                errors.append(f"不能修改超级管理员 {user.username} 的状态")
                continue
            old_values["is_admin"] = user.is_admin
            new_values["is_admin"] = data.is_admin
            user.is_admin = data.is_admin
        
        log = OperationLog(
            admin_id=current_user.id,
            admin_username=current_user.username,
            operation_type=OperationType.UPDATE,
            target_type="user",
            target_id=user.id,
            target_name=user.username,
            old_value=json.dumps(old_values, ensure_ascii=False),
            new_value=json.dumps(new_values, ensure_ascii=False),
            description="批量更新用户",
            ip_address=request.client.host if request.client else None
        )
        db.add(log)
        updated += 1
    
    db.commit()
    
    return BatchOperationResult(
        success=len(errors) == 0,
        total=len(data.user_ids),
        updated=updated,
        failed=len(errors),
        errors=errors
    )

def init_default_configs():
    db = next(get_db())
    
    default_configs = [
        {
            "config_key": "lottery.cost_per_spin",
            "config_value": "1000",
            "config_type": "integer",
            "description": "每次抽奖消耗的钻石数量",
            "is_editable": True
        },
        {
            "config_key": "lottery.new_user_bonus",
            "config_value": "10000",
            "config_type": "integer",
            "description": "新用户注册赠送的钻石数量",
            "is_editable": True
        },
        {
            "config_key": "diamonds.exchange_rate",
            "config_value": "100",
            "config_type": "integer",
            "description": "1元人民币兑换的钻石数量",
            "is_editable": True
        },
        {
            "config_key": "lottery.daily_limit",
            "config_value": "100",
            "config_type": "integer",
            "description": "每个用户每天最大抽奖次数（0表示不限制）",
            "is_editable": True
        },
        {
            "config_key": "system.maintenance_mode",
            "config_value": "false",
            "config_type": "boolean",
            "description": "系统维护模式开关",
            "is_editable": True
        },
        {
            "config_key": "system.register_enabled",
            "config_value": "true",
            "config_type": "boolean",
            "description": "是否允许新用户注册",
            "is_editable": True
        },
        {
            "config_key": "lottery.jackpot_threshold",
            "config_value": "10000",
            "config_type": "integer",
            "description": "大奖阈值（钻石价值大于等于此值的奖品视为大奖），设为0表示使用固定大奖列表",
            "is_editable": True
        },
        {
            "config_key": "commission.rate",
            "config_value": "0.00",
            "config_type": "decimal",
            "description": "佣金比例（0-1之间的小数，例如0.05表示5%），只有超级管理员可以修改",
            "is_editable": True
        },
        {
            "config_key": "checkin.diamonds_reward",
            "config_value": "100",
            "config_type": "integer",
            "description": "每日签到赠送的钻石数量",
            "is_editable": True
        },
        {
            "config_key": "checkin.lottery_count_reward",
            "config_value": "10",
            "config_type": "integer",
            "description": "每日签到赠送的抽奖次数",
            "is_editable": True
        }
    ]
    
    for config_data in default_configs:
        existing = db.query(SystemConfig).filter(
            SystemConfig.config_key == config_data["config_key"]
        ).first()
        
        if not existing:
            config = SystemConfig(
                config_key=config_data["config_key"],
                config_value=config_data["config_value"],
                config_type=config_data["config_type"],
                description=config_data["description"],
                is_editable=config_data["is_editable"]
            )
            db.add(config)
    
    db.commit()

def _get_gender_stats_internal(db: Session):
    male = db.query(User).filter(User.gender == "male").count()
    female = db.query(User).filter(User.gender == "female").count()
    other = db.query(User).filter(User.gender == "other").count()
    unknown = db.query(User).filter(User.gender == None).count()
    
    return GenderStats(
        male=male,
        female=female,
        other=other,
        unknown=unknown
    )

@router.get("/stats/gender", response_model=GenderStats)
def get_gender_stats(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    return _get_gender_stats_internal(db)

def _get_age_stats_internal(db: Session):
    age_groups = []
    
    age_ranges = [
        ("0-17", 0, 17),
        ("18-24", 18, 24),
        ("25-34", 25, 34),
        ("35-44", 35, 44),
        ("45-54", 45, 54),
        ("55-64", 55, 64),
        ("65+", 65, None),
    ]
    
    for group_name, min_age, max_age in age_ranges:
        if max_age is None:
            count = db.query(User).filter(User.age >= min_age).count()
        else:
            count = db.query(User).filter(
                User.age >= min_age,
                User.age <= max_age
            ).count()
        age_groups.append(AgeGroupStats(group=group_name, count=count))
    
    return AgeStats(age_groups=age_groups)

@router.get("/stats/age", response_model=AgeStats)
def get_age_stats(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    return _get_age_stats_internal(db)

def _get_region_stats_internal(db: Session, limit: int = 15):
    provinces = db.query(
        User.province,
        func.count(User.id).label("count")
    ).filter(
        User.province != None,
        User.province != ""
    ).group_by(
        User.province
    ).order_by(
        desc("count")
    ).limit(limit).all()
    
    province_stats = []
    for prov, count in provinces:
        province_stats.append({
            "province": prov,
            "count": count
        })
    
    return RegionStats(provinces=province_stats)

@router.get("/stats/region", response_model=RegionStats)
def get_region_stats(
    limit: int = Query(15, ge=1, le=50),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    return _get_region_stats_internal(db, limit)

def _get_lottery_type_stats_internal(db: Session):
    type_stats = db.query(
        LotteryRecord.lottery_type_id,
        func.count(LotteryRecord.id).label("count")
    ).group_by(
        LotteryRecord.lottery_type_id
    ).all()
    
    lottery_type_map = {}
    for lt in db.query(LotteryType).all():
        lottery_type_map[lt.id] = lt
    
    result = []
    for type_id, count in type_stats:
        if type_id in lottery_type_map:
            lt = lottery_type_map[type_id]
            result.append({
                "lottery_type_id": type_id,
                "lottery_type_name": lt.name,
                "type_code": lt.type_code,
                "count": count
            })
    
    return sorted(result, key=lambda x: x["count"], reverse=True)

@router.get("/stats/lottery-types")
def get_lottery_type_stats(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    return _get_lottery_type_stats_internal(db)

@router.get("/stats/dashboard")
def get_dashboard_stats(
    days: int = Query(7, ge=1, le=30),
    region_limit: int = Query(15, ge=1, le=50),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    user_stats = _get_user_stats_internal(db)
    lottery_stats = get_lottery_stats_wrapper(db)
    order_stats = _get_order_stats_internal(db)
    trend_stats = _get_trend_stats_internal(db, days)
    gender_stats = _get_gender_stats_internal(db)
    age_stats = _get_age_stats_internal(db)
    region_stats = _get_region_stats_internal(db, region_limit)
    lottery_type_stats = _get_lottery_type_stats_internal(db)
    
    return {
        "user_stats": user_stats,
        "lottery_stats": lottery_stats,
        "order_stats": order_stats,
        "trend_stats": trend_stats,
        "gender_stats": gender_stats,
        "age_stats": age_stats,
        "region_stats": region_stats,
        "lottery_type_stats": lottery_type_stats
    }

def get_lottery_stats_wrapper(db: Session):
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

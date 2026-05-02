from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List
from datetime import datetime, timedelta
from app.database import get_db
from app.models import User, LotteryRecord, LotteryType

router = APIRouter(prefix="/ranking", tags=["排行榜"])


class RankingResponse:
    def __init__(self, user_id: int, username: str, nickname: Optional[str], 
                 rank_value: int, avatar: Optional[str] = None):
        self.user_id = user_id
        self.username = username
        self.nickname = nickname
        self.rank_value = rank_value
        self.avatar = avatar


def get_user_display_name(user: User) -> str:
    if user.nickname:
        return user.nickname
    if user.username:
        if len(user.username) <= 4:
            return user.username
        return user.username[:2] + "****" + user.username[-2:] if len(user.username) > 6 else user.username[:2] + "****"
    return "匿名用户"


@router.get("/lottery-count")
def get_lottery_count_ranking(
    lottery_type_id: Optional[int] = Query(None, description="抽奖类型ID，不传则为总榜"),
    days: Optional[int] = Query(None, description="统计天数，不传则为全部时间"),
    limit: int = Query(20, ge=1, le=100, description="返回条数"),
    db: Session = Depends(get_db)
):
    query = db.query(
        LotteryRecord.user_id,
        func.count(LotteryRecord.id).label("total_count")
    )
    
    if lottery_type_id is not None:
        query = query.filter(LotteryRecord.lottery_type_id == lottery_type_id)
    else:
        query = query.filter(LotteryRecord.lottery_type_id.is_(None))
    
    if days is not None:
        start_date = datetime.utcnow() - timedelta(days=days)
        query = query.filter(LotteryRecord.created_at >= start_date)
    
    records = query.group_by(LotteryRecord.user_id).order_by(
        func.count(LotteryRecord.id).desc()
    ).limit(limit).all()
    
    result = []
    for record in records:
        user = db.query(User).filter(User.id == record.user_id).first()
        if user:
            result.append({
                "user_id": user.id,
                "username": get_user_display_name(user),
                "nickname": user.nickname,
                "avatar": user.avatar,
                "total_count": record.total_count
            })
    
    return {
        "success": True,
        "data": {
            "ranking_type": "lottery_count",
            "lottery_type_id": lottery_type_id,
            "days": days,
            "list": result
        }
    }


@router.get("/prize-value")
def get_prize_value_ranking(
    lottery_type_id: Optional[int] = Query(None, description="抽奖类型ID，不传则为总榜"),
    days: Optional[int] = Query(None, description="统计天数，不传则为全部时间"),
    limit: int = Query(20, ge=1, le=100, description="返回条数"),
    db: Session = Depends(get_db)
):
    query = db.query(
        LotteryRecord.user_id,
        func.sum(LotteryRecord.diamonds_earned).label("total_value")
    ).filter(LotteryRecord.diamonds_earned > 0)
    
    if lottery_type_id is not None:
        query = query.filter(LotteryRecord.lottery_type_id == lottery_type_id)
    else:
        query = query.filter(LotteryRecord.lottery_type_id.is_(None))
    
    if days is not None:
        start_date = datetime.utcnow() - timedelta(days=days)
        query = query.filter(LotteryRecord.created_at >= start_date)
    
    records = query.group_by(LotteryRecord.user_id).order_by(
        func.sum(LotteryRecord.diamonds_earned).desc()
    ).limit(limit).all()
    
    result = []
    for record in records:
        user = db.query(User).filter(User.id == record.user_id).first()
        if user:
            result.append({
                "user_id": user.id,
                "username": get_user_display_name(user),
                "nickname": user.nickname,
                "avatar": user.avatar,
                "total_value": int(record.total_value or 0)
            })
    
    return {
        "success": True,
        "data": {
            "ranking_type": "prize_value",
            "lottery_type_id": lottery_type_id,
            "days": days,
            "list": result
        }
    }


@router.get("/all-types")
def get_all_types_ranking(
    days: Optional[int] = Query(None, description="统计天数，不传则为全部时间"),
    limit: int = Query(10, ge=1, le=50, description="返回条数"),
    db: Session = Depends(get_db)
):
    lottery_types = db.query(LotteryType).filter(
        LotteryType.is_active == True
    ).order_by(LotteryType.sort_order.asc(), LotteryType.id.asc()).all()
    
    type_rankings = []
    
    for lt in lottery_types:
        count_records = db.query(
            LotteryRecord.user_id,
            func.count(LotteryRecord.id).label("total_count")
        ).filter(
            LotteryRecord.lottery_type_id == lt.id
        )
        
        if days is not None:
            start_date = datetime.utcnow() - timedelta(days=days)
            count_records = count_records.filter(LotteryRecord.created_at >= start_date)
        
        count_records = count_records.group_by(
            LotteryRecord.user_id
        ).order_by(
            func.count(LotteryRecord.id).desc()
        ).limit(limit).all()
        
        count_list = []
        for record in count_records:
            user = db.query(User).filter(User.id == record.user_id).first()
            if user:
                count_list.append({
                    "user_id": user.id,
                    "username": get_user_display_name(user),
                    "nickname": user.nickname,
                    "avatar": user.avatar,
                    "total_count": record.total_count
                })
        
        value_records = db.query(
            LotteryRecord.user_id,
            func.sum(LotteryRecord.diamonds_earned).label("total_value")
        ).filter(
            LotteryRecord.lottery_type_id == lt.id,
            LotteryRecord.diamonds_earned > 0
        )
        
        if days is not None:
            start_date = datetime.utcnow() - timedelta(days=days)
            value_records = value_records.filter(LotteryRecord.created_at >= start_date)
        
        value_records = value_records.group_by(
            LotteryRecord.user_id
        ).order_by(
            func.sum(LotteryRecord.diamonds_earned).desc()
        ).limit(limit).all()
        
        value_list = []
        for record in value_records:
            user = db.query(User).filter(User.id == record.user_id).first()
            if user:
                value_list.append({
                    "user_id": user.id,
                    "username": get_user_display_name(user),
                    "nickname": user.nickname,
                    "avatar": user.avatar,
                    "total_value": int(record.total_value or 0)
                })
        
        type_rankings.append({
            "lottery_type_id": lt.id,
            "lottery_type_name": lt.name,
            "count_ranking": count_list,
            "value_ranking": value_list
        })
    
    return {
        "success": True,
        "data": {
            "days": days,
            "type_rankings": type_rankings
        }
    }


@router.get("/summary")
def get_ranking_summary(
    days: Optional[int] = Query(7, description="统计天数，默认7天"),
    limit: int = Query(10, ge=1, le=50, description="返回条数"),
    db: Session = Depends(get_db)
):
    count_query = db.query(
        LotteryRecord.user_id,
        func.count(LotteryRecord.id).label("total_count")
    )
    
    if days is not None:
        start_date = datetime.utcnow() - timedelta(days=days)
        count_query = count_query.filter(LotteryRecord.created_at >= start_date)
    
    count_records = count_query.group_by(
        LotteryRecord.user_id
    ).order_by(
        func.count(LotteryRecord.id).desc()
    ).limit(limit).all()
    
    count_ranking = []
    for record in count_records:
        user = db.query(User).filter(User.id == record.user_id).first()
        if user:
            count_ranking.append({
                "user_id": user.id,
                "username": get_user_display_name(user),
                "nickname": user.nickname,
                "avatar": user.avatar,
                "total_count": record.total_count
            })
    
    value_query = db.query(
        LotteryRecord.user_id,
        func.sum(LotteryRecord.diamonds_earned).label("total_value")
    ).filter(LotteryRecord.diamonds_earned > 0)
    
    if days is not None:
        start_date = datetime.utcnow() - timedelta(days=days)
        value_query = value_query.filter(LotteryRecord.created_at >= start_date)
    
    value_records = value_query.group_by(
        LotteryRecord.user_id
    ).order_by(
        func.sum(LotteryRecord.diamonds_earned).desc()
    ).limit(limit).all()
    
    value_ranking = []
    for record in value_records:
        user = db.query(User).filter(User.id == record.user_id).first()
        if user:
            value_ranking.append({
                "user_id": user.id,
                "username": get_user_display_name(user),
                "nickname": user.nickname,
                "avatar": user.avatar,
                "total_value": int(record.total_value or 0)
            })
    
    lottery_types = db.query(LotteryType).filter(
        LotteryType.is_active == True
    ).order_by(LotteryType.sort_order.asc(), LotteryType.id.asc()).all()
    
    type_list = [{"id": lt.id, "name": lt.name} for lt in lottery_types]
    
    return {
        "success": True,
        "data": {
            "days": days,
            "count_ranking": count_ranking,
            "value_ranking": value_ranking,
            "lottery_types": type_list
        }
    }

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime, timedelta

from app.database import get_db
from app.models import JackpotNotice
from app.schemas import JackpotNoticesResponse, JackpotNoticeResponse

router = APIRouter(prefix="/api/jackpot-notices", tags=["中奖通知"])

@router.get("", response_model=JackpotNoticesResponse)
def get_jackpot_notices(
    last_id: Optional[int] = Query(None, description="上次获取的最后一条通知ID"),
    limit: int = Query(10, ge=1, le=50, description="获取数量"),
    db: Session = Depends(get_db)
):
    query = db.query(JackpotNotice).filter(JackpotNotice.is_broadcast == True)
    
    if last_id is not None:
        query = query.filter(JackpotNotice.id > last_id)
    
    notices = query.order_by(JackpotNotice.created_at.desc()).limit(limit).all()
    
    notices = list(reversed(notices))
    
    latest_id = notices[-1].id if notices else last_id
    
    return JackpotNoticesResponse(
        notices=[JackpotNoticeResponse.from_orm(n) for n in notices],
        latest_id=latest_id
    )

@router.get("/latest", response_model=List[JackpotNoticeResponse])
def get_latest_jackpot_notices(
    minutes: int = Query(60, ge=1, le=1440, description="获取最近多少分钟内的通知"),
    limit: int = Query(20, ge=1, le=100, description="最多获取数量"),
    db: Session = Depends(get_db)
):
    time_threshold = datetime.utcnow() - timedelta(minutes=minutes)
    
    notices = db.query(JackpotNotice).filter(
        JackpotNotice.is_broadcast == True,
        JackpotNotice.created_at >= time_threshold
    ).order_by(JackpotNotice.created_at.desc()).limit(limit).all()
    
    notices = list(reversed(notices))
    
    return [JackpotNoticeResponse.from_orm(n) for n in notices]

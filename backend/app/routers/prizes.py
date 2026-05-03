from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from app.database import get_db
from app.models import User, Prize
from app.schemas import PrizeCreate, PrizeUpdate, PrizeResponse
from app.auth import get_current_user, get_current_admin_user, get_current_super_admin_user

router = APIRouter(prefix="/prizes", tags=["奖品"])

@router.get("/", response_model=List[PrizeResponse])
def get_prizes(
    include_inactive: bool = Query(False),
    db: Session = Depends(get_db)
):
    query = db.query(Prize)
    if not include_inactive:
        query = query.filter(Prize.is_active == True)
    
    prizes = query.order_by(Prize.sort_order.asc(), Prize.id.asc()).all()
    return prizes

@router.get("/{prize_id}", response_model=PrizeResponse)
def get_prize_by_id(
    prize_id: int,
    db: Session = Depends(get_db)
):
    prize = db.query(Prize).filter(Prize.id == prize_id).first()
    if not prize:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="奖品不存在"
        )
    return prize

@router.post("/", response_model=PrizeResponse, status_code=status.HTTP_201_CREATED)
def create_prize(
    prize_data: PrizeCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    new_prize = Prize(
        name=prize_data.name,
        emoji=prize_data.emoji,
        image=prize_data.image,
        description=prize_data.description,
        probability=prize_data.probability,
        quantity=prize_data.quantity,
        is_active=prize_data.is_active,
        sort_order=prize_data.sort_order,
        prize_type=prize_data.prize_type,
        value=prize_data.value
    )
    
    db.add(new_prize)
    db.commit()
    db.refresh(new_prize)
    
    return new_prize

@router.put("/{prize_id}", response_model=PrizeResponse)
def update_prize(
    prize_id: int,
    update_data: PrizeUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    prize = db.query(Prize).filter(Prize.id == prize_id).first()
    if not prize:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="奖品不存在"
        )
    
    update_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(prize, key, value)
    
    db.commit()
    db.refresh(prize)
    return prize

@router.delete("/{prize_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_prize(
    prize_id: int,
    current_user: User = Depends(get_current_super_admin_user),
    db: Session = Depends(get_db)
):
    prize = db.query(Prize).filter(Prize.id == prize_id).first()
    if not prize:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="奖品不存在"
        )
    
    db.delete(prize)
    db.commit()

@router.post("/batch", response_model=List[PrizeResponse])
def create_multiple_prizes(
    prizes_data: List[PrizeCreate],
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    created_prizes = []
    for prize_data in prizes_data:
        new_prize = Prize(
            name=prize_data.name,
            emoji=prize_data.emoji,
            image=prize_data.image,
            description=prize_data.description,
            probability=prize_data.probability,
            quantity=prize_data.quantity,
            is_active=prize_data.is_active,
            sort_order=prize_data.sort_order,
            prize_type=prize_data.prize_type,
            value=prize_data.value
        )
        db.add(new_prize)
        created_prizes.append(new_prize)
    
    db.commit()
    for prize in created_prizes:
        db.refresh(prize)
    
    return created_prizes

STOCK_WARNING_THRESHOLD = 10

@router.get("/stock-warning")
def get_stock_warning_prizes(
    threshold: int = Query(STOCK_WARNING_THRESHOLD, description="库存预警阈值"),
    db: Session = Depends(get_db)
):
    warning_prizes = db.query(Prize).filter(
        Prize.is_active == True,
        Prize.quantity != -1,
        Prize.quantity <= threshold
    ).order_by(Prize.quantity.asc(), Prize.sort_order.asc()).all()
    
    return {
        "success": True,
        "data": {
            "threshold": threshold,
            "warning_prizes": [
                {
                    "id": prize.id,
                    "name": prize.name,
                    "emoji": prize.emoji,
                    "quantity": prize.quantity,
                    "is_active": prize.is_active
                }
                for prize in warning_prizes
            ]
        }
    }

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional
from app.database import get_db
from app.models import User, LotteryType
from app.schemas import (
    LotteryTypeCreate, LotteryTypeUpdate, LotteryTypeResponse,
    PaginatedResponse, ApiResponse
)
from app.auth import get_current_user, get_current_admin_user

router = APIRouter(prefix="/lottery-types", tags=["抽奖类型"])

@router.get("", response_model=PaginatedResponse)
def get_lottery_types(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(LotteryType)
    
    if is_active is not None:
        query = query.filter(LotteryType.is_active == is_active)
    
    total = query.count()
    types = query.order_by(LotteryType.sort_order.asc(), LotteryType.id.asc()).offset((page - 1) * page_size).limit(page_size).all()
    
    return PaginatedResponse(
        total=total,
        page=page,
        page_size=page_size,
        data=[LotteryTypeResponse.from_orm(t) for t in types]
    )

@router.get("/all", response_model=list[LotteryTypeResponse])
def get_all_active_lottery_types(
    db: Session = Depends(get_db)
):
    types = db.query(LotteryType).filter(
        LotteryType.is_active == True
    ).order_by(LotteryType.sort_order.asc(), LotteryType.id.asc()).all()
    
    return [LotteryTypeResponse.from_orm(t) for t in types]

@router.get("/{type_id}", response_model=LotteryTypeResponse)
def get_lottery_type_by_id(
    type_id: int,
    db: Session = Depends(get_db)
):
    lottery_type = db.query(LotteryType).filter(LotteryType.id == type_id).first()
    if not lottery_type:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="抽奖类型不存在"
        )
    return LotteryTypeResponse.from_orm(lottery_type)

@router.get("/code/{type_code}", response_model=LotteryTypeResponse)
def get_lottery_type_by_code(
    type_code: str,
    db: Session = Depends(get_db)
):
    lottery_type = db.query(LotteryType).filter(LotteryType.type_code == type_code).first()
    if not lottery_type:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="抽奖类型不存在"
        )
    return LotteryTypeResponse.from_orm(lottery_type)

@router.post("", response_model=LotteryTypeResponse)
def create_lottery_type(
    data: LotteryTypeCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    existing = db.query(LotteryType).filter(LotteryType.type_code == data.type_code).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该类型代码已存在"
        )
    
    lottery_type = LotteryType(
        name=data.name,
        type_code=data.type_code,
        description=data.description,
        cover_image=data.cover_image,
        cost_per_spin=data.cost_per_spin,
        is_active=data.is_active,
        sort_order=data.sort_order
    )
    db.add(lottery_type)
    db.commit()
    db.refresh(lottery_type)
    
    return LotteryTypeResponse.from_orm(lottery_type)

@router.put("/{type_id}", response_model=LotteryTypeResponse)
def update_lottery_type(
    type_id: int,
    data: LotteryTypeUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    lottery_type = db.query(LotteryType).filter(LotteryType.id == type_id).first()
    if not lottery_type:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="抽奖类型不存在"
        )
    
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(lottery_type, key, value)
    
    db.commit()
    db.refresh(lottery_type)
    
    return LotteryTypeResponse.from_orm(lottery_type)

@router.delete("/{type_id}", response_model=ApiResponse)
def delete_lottery_type(
    type_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    lottery_type = db.query(LotteryType).filter(LotteryType.id == type_id).first()
    if not lottery_type:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="抽奖类型不存在"
        )
    
    db.delete(lottery_type)
    db.commit()
    
    return ApiResponse(
        success=True,
        message="删除成功"
    )

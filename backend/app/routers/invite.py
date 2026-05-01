from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import io
from app.database import get_db
from app.models import User
from app.schemas import UserResponse, PaginatedResponse, ApiResponse
from app.auth import get_current_user, get_current_admin_user, get_current_super_admin_user
from app.invite_service import invite_code_service
from app.config import settings


router = APIRouter(prefix="/invite", tags=["推广"])


class InviteStatsResponse(ApiResponse):
    total_invitees: int = 0
    active_invitees: int = 0
    invite_code: Optional[str] = None
    invite_link: Optional[str] = None


class InviteeResponse:
    id: int
    username: str
    phone: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


def get_invite_link(invite_code: str) -> str:
    base_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:5173')
    return f"{base_url}/register?invite_code={invite_code}"


@router.get("/my-code", response_model=ApiResponse)
def get_my_invite_code(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    code = invite_code_service.get_or_create_code(db, current_user)
    link = get_invite_link(code)
    
    return ApiResponse(
        success=True,
        message="获取成功",
        data={
            "invite_code": code,
            "invite_link": link
        }
    )


@router.get("/stats", response_model=ApiResponse)
def get_my_invite_stats(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    code = invite_code_service.get_or_create_code(db, current_user)
    link = get_invite_link(code)
    stats = invite_code_service.get_invitee_stats(db, current_user.id)
    
    return ApiResponse(
        success=True,
        message="获取成功",
        data={
            "invite_code": code,
            "invite_link": link,
            "total_invitees": stats["total_invitees"],
            "active_invitees": stats["active_invitees"]
        }
    )


@router.get("/invitees", response_model=PaginatedResponse)
def get_my_invitees(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    result = invite_code_service.get_invitee_list(db, current_user.id, page, page_size)
    
    return PaginatedResponse(
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        data=[{
            "id": u.id,
            "username": u.username,
            "phone": u.phone,
            "is_active": u.is_active,
            "created_at": u.created_at
        } for u in result["invitees"]]
    )


@router.get("/qrcode")
def get_invite_qrcode(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    try:
        import qrcode
        from PIL import Image
    except ImportError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="二维码生成库未安装，请联系管理员"
        )
    
    code = invite_code_service.get_or_create_code(db, current_user)
    link = get_invite_link(code)
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(link)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    
    return StreamingResponse(
        buf,
        media_type="image/png",
        headers={
            "X-Invite-Code": code,
            "X-Invite-Link": link,
            "Access-Control-Expose-Headers": "X-Invite-Code, X-Invite-Link"
        }
    )


@router.get("/inviter", response_model=ApiResponse)
def get_my_inviter(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not current_user.inviter_id:
        return ApiResponse(
            success=True,
            message="无邀请人",
            data=None
        )
    
    inviter = db.query(User).filter(User.id == current_user.inviter_id).first()
    
    if not inviter:
        return ApiResponse(
            success=True,
            message="邀请人不存在",
            data=None
        )
    
    return ApiResponse(
        success=True,
        message="获取成功",
        data={
            "id": inviter.id,
            "username": inviter.username
        }
    )


@router.get("/admin-stats", response_model=PaginatedResponse)
def get_all_admin_invite_stats(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_super_admin_user),
    db: Session = Depends(get_db)
):
    result = invite_code_service.get_all_admin_invite_stats(db, page, page_size)
    
    return PaginatedResponse(
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        data=result["stats"]
    )


@router.get("/commission/stats", response_model=ApiResponse)
def get_my_commission_stats(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    stats = invite_code_service.get_commission_stats(db, current_user.id)
    
    return ApiResponse(
        success=True,
        message="获取成功",
        data={
            "total_commission": stats["total_commission"],
            "total_orders": stats["total_orders"]
        }
    )


@router.get("/commission/list", response_model=PaginatedResponse)
def get_my_commission_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    result = invite_code_service.get_commission_list(db, current_user.id, page, page_size)
    
    return PaginatedResponse(
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        data=result["commissions"]
    )

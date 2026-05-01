import random
import string
from sqlalchemy.orm import Session
from app.models import User


class InviteCodeService:
    def __init__(self):
        self.code_length = 8
    
    def generate_code(self) -> str:
        chars = string.ascii_uppercase + string.digits
        return ''.join(random.choices(chars, k=self.code_length))
    
    def generate_unique_code(self, db: Session) -> str:
        while True:
            code = self.generate_code()
            existing = db.query(User).filter(User.invite_code == code).first()
            if not existing:
                return code
    
    def get_or_create_code(self, db: Session, user: User) -> str:
        if user.invite_code:
            return user.invite_code
        
        code = self.generate_unique_code(db)
        user.invite_code = code
        db.commit()
        return code
    
    def get_inviter_by_code(self, db: Session, code: str):
        if not code:
            return None
        code = code.strip().upper()
        return db.query(User).filter(User.invite_code == code).first()
    
    def bind_inviter(self, db: Session, new_user: User, inviter_code: str):
        if not inviter_code:
            return None
        
        inviter_code = inviter_code.strip().upper()
        inviter = db.query(User).filter(User.invite_code == inviter_code).first()
        
        if not inviter:
            return None
        
        if inviter.id == new_user.id:
            return None
        
        new_user.inviter_id = inviter.id
        db.commit()
        
        return inviter
    
    def get_invitee_stats(self, db: Session, user_id: int):
        from sqlalchemy import func
        
        total_invitees = db.query(func.count(User.id)).filter(
            User.inviter_id == user_id
        ).scalar() or 0
        
        active_invitees = db.query(func.count(User.id)).filter(
            User.inviter_id == user_id,
            User.is_active == True
        ).scalar() or 0
        
        recent_invitees = db.query(User).filter(
            User.inviter_id == user_id
        ).order_by(User.created_at.desc()).limit(10).all()
        
        return {
            "total_invitees": total_invitees,
            "active_invitees": active_invitees,
            "recent_invitees": recent_invitees
        }
    
    def get_invitee_list(self, db: Session, user_id: int, page: int = 1, page_size: int = 20):
        from sqlalchemy import func
        
        query = db.query(User).filter(User.inviter_id == user_id)
        
        total = query.count()
        
        invitees = query.order_by(User.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "invitees": invitees
        }


invite_code_service = InviteCodeService()

import random
import string
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import User, Order, Commission, OrderStatus
from decimal import Decimal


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
    
    def get_all_admin_invite_stats(self, db: Session, page: int = 1, page_size: int = 20):
        from sqlalchemy.orm import aliased
        
        Invitee = aliased(User)
        OrderAlias = aliased(Order)
        
        query = db.query(
            User.id,
            User.username,
            User.invite_code,
            User.created_at,
            User.is_active,
            func.count(Invitee.id).label('total_invitees'),
            func.count(func.distinct(OrderAlias.id)).label('paid_orders_count'),
            func.coalesce(func.sum(OrderAlias.amount_yuan), 0).label('total_recharge_amount'),
            func.coalesce(func.sum(Commission.commission_amount), 0).label('total_commission')
        ).filter(
            User.is_admin == True
        ).outerjoin(
            Invitee, Invitee.inviter_id == User.id
        ).outerjoin(
            OrderAlias, OrderAlias.user_id == Invitee.id
        ).outerjoin(
            Commission, Commission.user_id == User.id
        ).group_by(User.id)
        
        total = query.count()
        
        admin_stats = query.order_by(
            func.count(Invitee.id).desc(),
            func.coalesce(func.sum(OrderAlias.amount_yuan), 0).desc()
        ).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        results = []
        for stat in admin_stats:
            results.append({
                "admin_id": stat.id,
                "username": stat.username,
                "invite_code": stat.invite_code,
                "created_at": stat.created_at,
                "is_active": stat.is_active,
                "total_invitees": stat.total_invitees,
                "paid_orders_count": stat.paid_orders_count,
                "total_recharge_amount": stat.total_recharge_amount,
                "total_commission": float(stat.total_commission) if stat.total_commission else 0.0
            })
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "stats": results
        }
    
    def process_commission(self, db: Session, order: Order):
        from app.models import SystemConfig
        
        config = db.query(SystemConfig).filter(
            SystemConfig.config_key == "commission.rate"
        ).first()
        
        if not config:
            return None
        
        try:
            commission_rate = Decimal(config.config_value)
        except:
            return None
        
        if commission_rate <= 0:
            return None
        
        user = db.query(User).filter(User.id == order.user_id).first()
        if not user or not user.inviter_id:
            return None
        
        inviter = db.query(User).filter(User.id == user.inviter_id).first()
        if not inviter:
            return None
        
        commission_amount = Decimal(order.amount_yuan) * commission_rate
        
        commission = Commission(
            user_id=inviter.id,
            order_id=order.id,
            invitee_id=user.id,
            amount_yuan=order.amount_yuan,
            commission_rate=commission_rate,
            commission_amount=commission_amount,
            description=f"用户 {user.username} 充值 {order.amount_yuan} 元，佣金比例 {commission_rate*100}%"
        )
        
        db.add(commission)
        db.flush()
        
        return commission
    
    def get_commission_stats(self, db: Session, user_id: int):
        total_commission = db.query(
            func.coalesce(func.sum(Commission.commission_amount), 0)
        ).filter(
            Commission.user_id == user_id
        ).scalar()
        
        total_orders = db.query(
            func.count(Commission.id)
        ).filter(
            Commission.user_id == user_id
        ).scalar() or 0
        
        return {
            "total_commission": float(total_commission) if total_commission else 0.0,
            "total_orders": total_orders
        }
    
    def get_commission_list(self, db: Session, user_id: int, page: int = 1, page_size: int = 20):
        from sqlalchemy.orm import aliased
        
        Invitee = aliased(User)
        
        query = db.query(
            Commission.id,
            Commission.order_id,
            Commission.invitee_id,
            Commission.amount_yuan,
            Commission.commission_rate,
            Commission.commission_amount,
            Commission.description,
            Commission.created_at,
            Invitee.username.label('invitee_username')
        ).filter(
            Commission.user_id == user_id
        ).outerjoin(
            Invitee, Invitee.id == Commission.invitee_id
        )
        
        total = query.count()
        
        commissions = query.order_by(
            Commission.created_at.desc()
        ).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        results = []
        for comm in commissions:
            results.append({
                "id": comm.id,
                "order_id": comm.order_id,
                "invitee_id": comm.invitee_id,
                "invitee_username": comm.invitee_username,
                "amount_yuan": comm.amount_yuan,
                "commission_rate": float(comm.commission_rate),
                "commission_amount": float(comm.commission_amount),
                "description": comm.description,
                "created_at": comm.created_at
            })
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "commissions": results
        }


invite_code_service = InviteCodeService()

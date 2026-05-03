from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import engine, Base, get_db
from app.models import User, Prize, LotteryType
from app.auth import get_password_hash
from app.config import settings
from app.routers import auth, users, prizes, lottery, system, lottery_types, invite, jackpot_notice, checkin, ranking, prize_exchange
from app.routers.system import init_default_configs

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="抽奖系统API",
    description="一个完整的抽奖系统后端API，支持用户注册登录、钻石管理、抽奖功能和后台管理",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Captcha-Id"]
)

app.include_router(auth.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(prizes.router, prefix="/api")
app.include_router(lottery.router, prefix="/api")
app.include_router(system.router, prefix="/api")
app.include_router(lottery_types.router, prefix="/api")
app.include_router(invite.router, prefix="/api")
app.include_router(jackpot_notice.router)
app.include_router(checkin.router, prefix="/api")
app.include_router(ranking.router, prefix="/api")
app.include_router(prize_exchange.router, prefix="/api")

def init_default_lottery_types(db: Session):
    default_types = [
        {
            "name": "幸运圆盘",
            "type_code": "wheel",
            "description": "经典圆盘抽奖，转动转盘赢取奖品",
            "cover_image": None,
            "cost_per_spin": 1000,
            "is_active": True,
            "sort_order": 1
        },
        {
            "name": "九宫格抽奖",
            "type_code": "grid",
            "description": "跑马灯式九宫格抽奖，灯光闪烁不停",
            "cover_image": None,
            "cost_per_spin": 1000,
            "is_active": True,
            "sort_order": 2
        },
        {
            "name": "老虎机",
            "type_code": "slot",
            "description": "经典老虎机抽奖，三个滚轮图案相同即中奖",
            "cover_image": None,
            "cost_per_spin": 1000,
            "is_active": True,
            "sort_order": 3
        },
        {
            "name": "翻牌抽奖",
            "type_code": "card",
            "description": "多张卡片背面朝上，选中一张翻开，揭晓是否中奖",
            "cover_image": None,
            "cost_per_spin": 1000,
            "is_active": True,
            "sort_order": 4
        },
        {
            "name": "砸金蛋",
            "type_code": "hammer",
            "description": "选择一个金蛋，用小锤子砸开，赢取惊喜奖品",
            "cover_image": None,
            "cost_per_spin": 1000,
            "is_active": True,
            "sort_order": 5
        },
        {
            "name": "刮刮乐",
            "type_code": "scratch",
            "description": "模拟真实刮刮卡效果，用鼠标或手指涂抹刮开覆盖层",
            "cover_image": None,
            "cost_per_spin": 1000,
            "is_active": True,
            "sort_order": 6
        },
        {
            "name": "抽奖箱",
            "type_code": "box",
            "description": "摇晃抽奖箱，随机抽取一个幸运球，揭晓神秘奖品",
            "cover_image": None,
            "cost_per_spin": 1000,
            "is_active": True,
            "sort_order": 7
        }
    ]
    
    for type_data in default_types:
        existing = db.query(LotteryType).filter(
            LotteryType.type_code == type_data["type_code"]
        ).first()
        
        if not existing:
            lottery_type = LotteryType(
                name=type_data["name"],
                type_code=type_data["type_code"],
                description=type_data["description"],
                cover_image=type_data["cover_image"],
                cost_per_spin=type_data["cost_per_spin"],
                is_active=type_data["is_active"],
                sort_order=type_data["sort_order"]
            )
            db.add(lottery_type)
    
    db.commit()

def init_default_data():
    db = next(get_db())
    
    admin = db.query(User).filter(User.username == settings.ADMIN_USERNAME).first()
    if not admin:
        admin = User(
            username=settings.ADMIN_USERNAME,
            phone="13800138000",
            password_hash=get_password_hash(settings.ADMIN_PASSWORD),
            diamonds=9999999,
            is_active=True,
            is_admin=True,
            is_super_admin=True
        )
        db.add(admin)
    else:
        if not admin.is_super_admin:
            admin.is_super_admin = True
            admin.is_admin = True
    
    existing_prizes = db.query(Prize).count()
    if existing_prizes == 0:
        default_prizes = [
            {"name": "苹果手机", "emoji": "📱", "probability": 0.01, "sort_order": 1, "quantity": 100, "value": 50000},
            {"name": "华为手机", "emoji": "📲", "probability": 0.02, "sort_order": 2, "quantity": 100, "value": 30000},
            {"name": "苹果笔记本电脑", "emoji": "💻", "probability": 0.01, "sort_order": 3, "quantity": 50, "value": 100000},
            {"name": "1000元现金", "emoji": "💰", "probability": 0.02, "sort_order": 4, "quantity": -1, "value": 100000},
            {"name": "布娃娃", "emoji": "🧸", "probability": 0.15, "sort_order": 5, "quantity": -1, "value": 2000},
            {"name": "赛车玩具", "emoji": "🏎️", "probability": 0.15, "sort_order": 6, "quantity": -1, "value": 3000},
            {"name": "水杯", "emoji": "🥤", "probability": 0.20, "sort_order": 7, "quantity": -1, "value": 1000},
            {"name": "手链", "emoji": "📿", "probability": 0.15, "sort_order": 8, "quantity": -1, "value": 5000},
            {"name": "羽绒服", "emoji": "🧥", "probability": 0.04, "sort_order": 9, "quantity": 100, "value": 10000},
            {"name": "1000钻石", "emoji": "💎", "probability": 0.25, "sort_order": 10, "quantity": -1, "value": 1000},
        ]
        
        for prize_data in default_prizes:
            prize = Prize(
                name=prize_data["name"],
                emoji=prize_data["emoji"],
                probability=prize_data["probability"],
                sort_order=prize_data["sort_order"],
                is_active=True,
                quantity=prize_data["quantity"],
                original_quantity=prize_data["quantity"],
                value=prize_data["value"]
            )
            db.add(prize)
    
    init_default_lottery_types(db)
    db.commit()

@app.on_event("startup")
async def startup_event():
    init_default_data()
    init_default_configs()

@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <html>
        <head>
            <title>抽奖系统API</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 50px; text-align: center; }
                h1 { color: #333; }
                .container { max-width: 700px; margin: 0 auto; }
                .card { background: #f5f5f5; padding: 20px; border-radius: 10px; margin: 20px 0; }
                a { color: #007bff; text-decoration: none; }
                a:hover { text-decoration: underline; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🎰 抽奖系统API</h1>
                <div class="card">
                    <p>欢迎使用抽奖系统API！</p>
                    <p>📚 <a href="/docs">查看API文档 (Swagger UI)</a></p>
                    <p>📖 <a href="/redoc">查看API文档 (ReDoc)</a></p>
                </div>
                <div class="card">
                    <h3>默认管理员账户</h3>
                    <p>用户名: admin</p>
                    <p>密码: admin123</p>
                </div>
                <div class="card">
                    <h3>系统配置</h3>
                    <p>购买比例: 1元 = 100钻石</p>
                    <p>抽奖消耗: 1000钻石/次</p>
                    <p>新用户赠送: 10000钻石</p>
                </div>
                <div class="card">
                    <h3>API模块</h3>
                    <p>✅ 认证模块 (auth)</p>
                    <p>✅ 用户管理 (users)</p>
                    <p>✅ 奖品管理 (prizes)</p>
                    <p>✅ 抽奖功能 (lottery)</p>
                    <p>✅ 系统管理 (system)</p>
                </div>
            </div>
        </body>
    </html>
    """

@app.get("/health")
def health_check():
    return {"status": "healthy", "message": "抽奖系统API运行正常"}

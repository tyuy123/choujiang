from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import engine, Base, get_db
from app.models import User, Prize
from app.auth import get_password_hash
from app.config import settings
from app.routers import auth, users, prizes, lottery

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="抽奖系统API",
    description="一个完整的抽奖系统后端API，支持用户注册登录、钻石管理、抽奖功能和后台管理",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(prizes.router, prefix="/api")
app.include_router(lottery.router, prefix="/api")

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
            is_admin=True
        )
        db.add(admin)
    
    existing_prizes = db.query(Prize).count()
    if existing_prizes == 0:
        default_prizes = [
            {"name": "苹果手机", "emoji": "📱", "probability": 0.01, "sort_order": 1},
            {"name": "华为手机", "emoji": "📲", "probability": 0.02, "sort_order": 2},
            {"name": "苹果笔记本电脑", "emoji": "💻", "probability": 0.01, "sort_order": 3},
            {"name": "1000元现金", "emoji": "💰", "probability": 0.02, "sort_order": 4},
            {"name": "布娃娃", "emoji": "🧸", "probability": 0.15, "sort_order": 5},
            {"name": "赛车玩具", "emoji": "🏎️", "probability": 0.15, "sort_order": 6},
            {"name": "水杯", "emoji": "🥤", "probability": 0.20, "sort_order": 7},
            {"name": "手链", "emoji": "📿", "probability": 0.15, "sort_order": 8},
            {"name": "羽绒服", "emoji": "🧥", "probability": 0.04, "sort_order": 9},
            {"name": "1000钻石", "emoji": "💎", "probability": 0.25, "sort_order": 10},
        ]
        
        for prize_data in default_prizes:
            prize = Prize(
                name=prize_data["name"],
                emoji=prize_data["emoji"],
                probability=prize_data["probability"],
                sort_order=prize_data["sort_order"],
                is_active=True,
                quantity=-1
            )
            db.add(prize)
    
    db.commit()

@app.on_event("startup")
async def startup_event():
    init_default_data()

@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <html>
        <head>
            <title>抽奖系统API</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 50px; text-align: center; }
                h1 { color: #333; }
                .container { max-width: 600px; margin: 0 auto; }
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
                    <h3>购买比例</h3>
                    <p>1元 = 100钻石</p>
                    <p>每次抽奖消耗: 1000钻石</p>
                </div>
            </div>
        </body>
    </html>
    """

@app.get("/health")
def health_check():
    return {"status": "healthy", "message": "抽奖系统API运行正常"}

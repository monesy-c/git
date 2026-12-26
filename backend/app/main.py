"""
学途智导 - FastAPI主应用入口

说明：
- 运行方式：uvicorn app.main:app --reload --port 8000
- 或直接：python -m app.main
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import CORS_ORIGINS
from app.core.database import init_db
from app.core.stats import tracker

# 导入所有路由
from app.api import auth, courses, qa, competitions, plans, reports
from app.api import admin as admin_api
from app.api import dashboard, team


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化数据库
    print("正在初始化数据库...")
    init_db()
    print("数据库初始化完成")
    print("=" * 50)
    print("学途智导服务启动完成 ✓")
    print("  接口文档: http://127.0.0.1:8000/docs")
    print("  健康检查: http://127.0.0.1:8000/health")
    print("  提示：这个窗口会一直停在这里，这是正常现象，不要关闭")
    print("=" * 50)
    yield
    # 关闭时清理
    print("学途智导服务已关闭")


# 创建FastAPI应用
app = FastAPI(
    title="学途智导 - AI学业规划与竞赛导航助手",
    description="面向高校大学生的AI学业规划网页应用，基于RAG知识库，"
               "输入个人成绩、专业、目标，自动生成学业路线、竞赛推荐、绩点测算、备考规划、风险提醒。",
    version="1.0.0",
    lifespan=lifespan
)

# 配置CORS（跨域资源共享，允许前端访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def track_requests(request: Request, call_next):
    """记录访问流水，供 /api/admin/dashboard 展示"""
    response = await call_next(request)
    path = request.url.path
    if not path.startswith("/api/admin") and not path.startswith("/hybridaction"):
        user_id = None
        auth_header = request.headers.get("authorization", "")
        if auth_header.lower().startswith("bearer "):
            try:
                from jose import jwt as jose_jwt
                user_id = jose_jwt.get_unverified_claims(auth_header[7:]).get("user_id")
            except Exception:
                user_id = None
        # 走 Cloudflare 隧道时真实访客 IP 在这些头里，直连时退回 socket 地址
        client_ip = (
            request.headers.get("cf-connecting-ip")
            or (request.headers.get("x-forwarded-for", "").split(",")[0].strip())
            or (request.client.host if request.client else "")
        )
        tracker.record(
            user_id=user_id,
            method=request.method,
            path=path,
            status_code=response.status_code,
            ip=client_ip,
        )
    return response

# 注册路由
app.include_router(auth.router)
app.include_router(courses.router)
app.include_router(qa.router)
app.include_router(competitions.router)
app.include_router(plans.router)
app.include_router(reports.router)
app.include_router(admin_api.router)
app.include_router(dashboard.router)
app.include_router(team.router)


@app.get("/", summary="服务信息")
def root():
    """服务根路径，返回API基本信息"""
    return {
        "name": "学途智导 API",
        "version": "1.0.0",
        "description": "AI学业规划与竞赛导航助手",
        "docs": "/docs",
        "endpoints": {
            "认证": "/api/auth",
            "课程绩点": "/api/courses",
            "AI问答": "/api/qa",
            "竞赛推荐": "/api/competitions",
            "学业规划": "/api/plans",
            "学业报告": "/api/reports"
        }
    }


@app.get("/health", summary="健康检查")
def health_check():
    """健康检查接口"""
    return {"status": "ok", "service": "学途智导"}


if __name__ == "__main__":
    import uvicorn
    from app.config import HOST, PORT
    uvicorn.run("app.main:app", host=HOST, port=PORT, reload=True)

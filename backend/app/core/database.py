"""
数据库连接和会话管理
"""

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker
from app.config import DATABASE_URL
from app.models.models import Base
import os

# 确保数据目录存在
os.makedirs("data", exist_ok=True)

# 创建引擎
# SQLite需要特殊处理，关闭线程检查以便FastAPI并发访问
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
    echo=False  # 关闭SQL日志，生产环境可设为True调试
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """初始化数据库，创建所有表，并补上旧库缺失的列（轻量迁移）"""
    Base.metadata.create_all(bind=engine)

    # 轻量迁移：为已存在的 user_courses 表补上 semester 列
    try:
        inspector = inspect(engine)
        if "user_courses" in inspector.get_table_names():
            cols = {c["name"] for c in inspector.get_columns("user_courses")}
            if "semester" not in cols:
                with engine.begin() as conn:
                    conn.execute(text("ALTER TABLE user_courses ADD COLUMN semester VARCHAR(20)"))
                print("已为 user_courses 表补充 semester 列")
    except Exception as e:
        print(f"迁移检查跳过: {e}")

    print("数据库初始化完成")


def get_db():
    """获取数据库会话（依赖注入用）"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

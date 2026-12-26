"""
学途智导 RAG服务 - FastAPI主应用入口

说明：
- 启动命令：uvicorn main:app --reload --port 8001
- 或直接：python main.py
"""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import HOST, PORT, CORS_ORIGINS, LOG_LEVEL

# 配置日志
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="学途智导 RAG API",
    description="""
## 学途智导——AI学业规划与竞赛导航助手

基于RAG（检索增强生成）技术的学业规划服务，读取本地PDF知识库
（培养方案、竞赛通知等），根据用户个人情况返回个性化建议。

### 核心接口

- **RAG问答** `/api/ask` - 基于知识库的专业问答
- **学业规划** `/api/plan` - 个性化学业路线与竞赛推荐

### 使用前准备

1. 将PDF文件放入 `data/pdfs/` 目录
2. 运行 `python scripts/init_knowledge_base.py` 初始化知识库
3. （可选）配置大模型API Key获得更好的回答质量
    """,
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
from api.routes import router
app.include_router(router)


@app.on_event("startup")
def startup():
    """应用启动时执行"""
    logger.info("=" * 50)
    logger.info("学途智导 RAG服务启动中...")
    logger.info("=" * 50)

    # 预加载向量库
    try:
        from services.rag_service import rag_service
        if rag_service.is_ready():
            logger.info("✓ 向量库加载成功")
        else:
            logger.warning("⚠ 向量库未就绪，请先运行初始化脚本")

        if rag_service.llm:
            logger.info("✓ 大模型已配置")
        else:
            logger.info("⚠ 未配置大模型API，使用本地规则引擎")

    except Exception as e:
        logger.error(f"启动检查失败: {e}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=HOST, port=PORT, reload=True)

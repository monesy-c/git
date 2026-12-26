# ============================================
# 学途智导 配置文件
# 说明：所有配置项都有默认值，开箱即用
# ============================================

import os

# 数据库配置（默认SQLite，零配置）
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/app.db")

# JWT配置
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-this-to-your-secret-key-in-production")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))

# 大模型配置
# 支持OpenAI兼容接口（可对接国内各种大模型）
# 如果设置为空，RAG将使用本地规则引擎（无需API Key）
OPENAI_API_BASE = os.getenv("OPENAI_API_BASE", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

# 向量库配置
CHROMA_PATH = os.getenv("CHROMA_PATH", "./data/chroma_db")

# 嵌入模型（只在本地已缓存时才会加载，避免离线启动卡住）
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

# 知识库配置
KNOWLEDGE_BASE_PATH = os.getenv("KNOWLEDGE_BASE_PATH", "./data/knowledge_base")

# 服务配置
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
CORS_ORIGINS = ["http://localhost:5173", "http://localhost:8080"]

# 文件上传配置
UPLOAD_PATH = os.getenv("UPLOAD_PATH", "./data/uploads")
MAX_UPLOAD_SIZE = int(os.getenv("MAX_UPLOAD_SIZE", str(10 * 1024 * 1024)))  # 10MB，单位：字节

# 日志配置
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

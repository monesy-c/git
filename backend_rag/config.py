"""
学途智导 RAG服务 配置文件

说明：
- 所有配置项都有默认值，开箱即用
- 首次运行需要先执行 python scripts/init_knowledge_base.py 初始化知识库
"""

import os

# ===== 基础路径配置 =====
# 项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# PDF存放目录（把培养方案、竞赛通知等PDF放到这个目录下）
PDF_DIR = os.path.join(BASE_DIR, "data", "pdfs")

# 向量数据库存储路径
CHROMA_PATH = os.path.join(BASE_DIR, "data", "chroma_db")

# ===== 服务配置 =====
HOST = "0.0.0.0"
PORT = 8001
CORS_ORIGINS = ["http://localhost:5173", "http://localhost:8080", "*"]

# ===== RAG配置 =====
# 文本分割参数
CHUNK_SIZE = 500       # 每个文本块的最大字符数
CHUNK_OVERLAP = 50     # 相邻块的重叠字符数

# 检索参数
TOP_K = 4              # 检索返回的最相关文档数量

# Embedding模型（本地运行，首次使用会自动下载模型）
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# ===== 大模型配置（可选） =====
# 支持OpenAI兼容接口（可对接国内模型如通义千问、智谱GLM、DeepSeek等）
# 如果设置为空，将使用本地规则引擎作为降级方案
OPENAI_API_BASE = os.getenv("OPENAI_API_BASE", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

# ===== 日志配置 =====
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

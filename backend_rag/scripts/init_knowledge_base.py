"""
知识库初始化脚本

说明：
- 读取 data/pdfs/ 目录下的所有PDF文件
- 提取文本、分割、向量化、存入ChromaDB
- 首次运行必须执行，之后只需在PDF更新后重新运行

运行方式：
    python scripts/init_knowledge_base.py

前置条件：
    - data/pdfs/ 目录下有PDF文件
    - 已安装所有依赖（pip install -r requirements.txt）
"""

import sys
import os
import logging

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger(__name__)


def init_knowledge_base():
    """初始化知识库"""
    from config import PDF_DIR, CHROMA_PATH
    from core.pdf_loader import load_documents
    from core.vector_store import VectorStore
    from config import EMBEDDING_MODEL

    logger.info("=" * 50)
    logger.info("学途智导 - 知识库初始化")
    logger.info("=" * 50)

    # 检查PDF目录
    if not os.path.exists(PDF_DIR):
        logger.error(f"PDF目录不存在: {PDF_DIR}")
        logger.info("请创建该目录并放入PDF文件")
        return False

    pdf_files = [f for f in os.listdir(PDF_DIR) if f.lower().endswith(".pdf")]
    if not pdf_files:
        logger.warning(f"PDF目录中没有PDF文件: {PDF_DIR}")
        logger.info("请将培养方案、竞赛通知等PDF文件放入该目录")
        return False

    logger.info(f"发现 {len(pdf_files)} 个PDF文件：")
    for f in pdf_files:
        logger.info(f"  - {f}")

    # 加载PDF文档
    logger.info("\n[1/3] 加载PDF文档...")
    documents = load_documents(PDF_DIR)
    if not documents:
        logger.error("未能加载任何文档，初始化失败")
        return False

    logger.info(f"✓ 成功加载 {len(documents)} 个文档片段")

    # 构建向量索引
    logger.info("\n[2/3] 构建向量索引（首次运行需下载Embedding模型，约200MB）...")
    vector_store = VectorStore(CHROMA_PATH, EMBEDDING_MODEL)
    vector_store.build_index(documents)

    # 统计信息
    logger.info("\n[3/3] 验证知识库...")
    if vector_store.is_index_exist():
        logger.info(f"✓ 向量库已构建，存储于: {CHROMA_PATH}")
    else:
        logger.error("✗ 向量库构建失败")
        return False

    # 总结
    logger.info("\n" + "=" * 50)
    logger.info("知识库初始化完成！")
    logger.info(f"  PDF文件数: {len(pdf_files)}")
    logger.info(f"  文档片段数: {len(documents)}")
    logger.info(f"  向量库路径: {CHROMA_PATH}")
    logger.info("=" * 50)
    logger.info("\n可以启动服务了：")
    logger.info("  uvicorn main:app --reload --port 8001")
    logger.info("  或 python main.py")

    return True


if __name__ == "__main__":
    success = init_knowledge_base()
    sys.exit(0 if success else 1)

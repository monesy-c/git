"""
向量存储管理

说明：
- 使用ChromaDB作为本地向量数据库
- 使用sentence-transformers作为Embedding模型（支持中文，本地运行）
- 持久化存储，避免重复计算
"""

import os
import logging
from typing import List, Optional
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

logger = logging.getLogger(__name__)


class VectorStore:
    """向量数据库管理器"""

    def __init__(self, persist_dir: str, embedding_model: str):
        """
        初始化向量存储
        Args:
            persist_dir: 持久化存储目录路径
            embedding_model: Embedding模型名称
        """
        self.persist_dir = persist_dir
        self.embeddings = HuggingFaceEmbeddings(model_name=embedding_model)
        self.vector_store = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""]
        )

    def build_index(self, documents: List[Document]) -> None:
        """
        构建向量索引（从头开始）

        Args:
            documents: 文档列表
        """
        logger.info(f"开始构建向量索引，共 {len(documents)} 个文档片段...")

        # 分割文档
        splits = self.text_splitter.split_documents(documents)
        logger.info(f"分割后共 {len(splits)} 个文本块")

        # 创建Chroma向量库（从头构建）
        os.makedirs(self.persist_dir, exist_ok=True)
        self.vector_store = Chroma.from_documents(
            documents=splits,
            embedding=self.embeddings,
            persist_directory=self.persist_dir
        )

        logger.info(f"✓ 向量索引构建完成，存储于: {self.persist_dir}")

    def load_index(self) -> bool:
        """
        加载已存在的向量索引

        Returns:
            是否成功加载
        """
        if not os.path.exists(self.persist_dir):
            logger.warning("向量数据库目录不存在，需要先构建索引")
            return False

        try:
            self.vector_store = Chroma(
                persist_directory=self.persist_dir,
                embedding_function=self.embeddings
            )
            logger.info(f"✓ 向量索引加载成功: {self.persist_dir}")
            return True
        except Exception as e:
            logger.error(f"加载向量索引失败: {e}")
            return False

    def is_index_exist(self) -> bool:
        """检查向量索引是否存在"""
        return os.path.exists(self.persist_dir) and os.listdir(self.persist_dir)

    def retrieve(self, query: str, top_k: int = 4) -> List[Document]:
        """
        检索最相关的文档

        Args:
            query: 查询文本
            top_k: 返回的最相关文档数量

        Returns:
            最相关的Document列表
        """
        if self.vector_store is None:
            logger.warning("向量库未加载，尝试加载...")
            if not self.load_index():
                return []

        try:
            # 相似度搜索
            results = self.vector_store.similarity_search_with_score(query, k=top_k)
            # 排序并返回Document
            sorted_docs = [doc for _, doc in sorted(results, key=lambda x: x[0])]
            return sorted_docs
        except Exception as e:
            logger.error(f"检索失败: {e}")
            return []

    def add_documents(self, documents: List[Document]) -> None:
        """
        增量添加文档到向量库

        Args:
            documents: 新文档列表
        """
        if self.vector_store is None:
            logger.warning("向量库未加载，无法添加文档")
            return

        try:
            splits = self.text_splitter.split_documents(documents)
            self.vector_store.add_documents(splits)
            logger.info(f"✓ 成功添加 {len(splits)} 个新文本块")
        except Exception as e:
            logger.error(f"添加文档失败: {e}")

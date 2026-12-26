"""
PDF文档加载器

说明：
- 支持批量加载指定目录下的所有PDF文件
- 自动提取文本内容，处理编码问题
- 保留文档来源信息，便于RAG检索时溯源
"""

import os
import logging
from typing import List, Dict, Any
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document

logger = logging.getLogger(__name__)


class PDFLoader:
    """PDF文档加载器"""

    def __init__(self, pdf_dir: str):
        """
        初始化PDF加载器
        Args:
            pdf_dir: PDF文件存放目录路径
        """
        self.pdf_dir = pdf_dir

    def load_all_pdfs(self) -> List[Document]:
        """
        加载指定目录下的所有PDF文件

        Returns:
            Document列表，每个Document包含一页或一段文本及其元数据
        """
        documents = []

        if not os.path.exists(self.pdf_dir):
            logger.warning(f"PDF目录不存在: {self.pdf_dir}")
            return documents

        # 遍历目录下所有PDF文件
        pdf_files = [f for f in os.listdir(self.pdf_dir) if f.lower().endswith(".pdf")]

        if not pdf_files:
            logger.warning(f"目录中没有PDF文件: {self.pdf_dir}")
            return documents

        logger.info(f"发现 {len(pdf_files)} 个PDF文件，开始加载...")

        for pdf_file in pdf_files:
            pdf_path = os.path.join(self.pdf_dir, pdf_file)
            try:
                # 使用PyPDFLoader加载PDF
                loader = PyPDFLoader(pdf_path)
                pdf_docs = loader.load()

                # 给每个文档添加来源元数据
                for doc in pdf_docs:
                    doc.metadata["source"] = pdf_file
                    doc.metadata["file_path"] = pdf_path
                    doc.metadata["doc_type"] = self._guess_doc_type(pdf_file)

                documents.extend(pdf_docs)
                logger.info(f"✓ 已加载: {pdf_file} ({len(pdf_docs)} 页)")

            except Exception as e:
                logger.error(f"✗ 加载失败: {pdf_file} - {e}")
                continue

        logger.info(f"加载完成，共 {len(documents)} 个文档片段")
        return documents

    def _guess_doc_type(self, filename: str) -> str:
        """
        根据文件名猜测文档类型
        Args:
            filename: 文件名
        Returns:
            文档类型：cultivation（培养方案）/ competition（竞赛通知）/ policy（政策文件）/ other
        """
        filename_lower = filename.lower()

        if "培养方案" in filename or "cultivation" in filename_lower or "curriculum" in filename_lower:
            return "cultivation"
        elif "竞赛" in filename or "competition" in filename_lower or "contest" in filename_lower:
            return "competition"
        elif "保研" in filename or "政策" in filename or "policy" in filename_lower:
            return "policy"
        else:
            return "other"


def load_documents(pdf_dir: str) -> List[Document]:
    """
    快捷函数：加载指定目录下所有PDF文档
    Args:
        pdf_dir: PDF文件目录
    Returns:
        Document列表
    """
    loader = PDFLoader(pdf_dir)
    return loader.load_all_pdfs()

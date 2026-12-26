"""
RAG核心服务

说明：
- 组合向量检索和大模型生成，实现完整的RAG流程
- 支持从PDF知识库检索相关内容，再让大模型结合用户信息生成回答
- 未配置大模型API时，自动降级为本地规则引擎
"""

import os
import json
import logging
from typing import List, Dict, Optional
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from config import (
    CHROMA_PATH, EMBEDDING_MODEL, OPENAI_API_BASE,
    OPENAI_API_KEY, OPENAI_MODEL, TOP_K, CHUNK_SIZE, CHUNK_OVERLAP
)
from core.vector_store import VectorStore

logger = logging.getLogger(__name__)


class RAGService:
    """RAG核心服务"""

    def __init__(self):
        self.vector_store = VectorStore(CHROMA_PATH, EMBEDDING_MODEL)
        self.llm = None
        self._init_llm()

    def _init_llm(self):
        """
        初始化大模型
        如果配置了API Key，使用真实大模型；否则使用降级方案
        """
        if OPENAI_API_KEY and OPENAI_API_BASE:
            try:
                self.llm = ChatOpenAI(
                    base_url=OPENAI_API_BASE,
                    api_key=OPENAI_API_KEY,
                    model=OPENAI_MODEL,
                    temperature=0.3,
                    max_tokens=1024
                )
                logger.info(f"✓ 大模型已配置: {OPENAI_MODEL}")
            except Exception as e:
                logger.warning(f"大模型初始化失败，使用降级方案: {e}")
                self.llm = None
        else:
            logger.info("⚠ 未配置OPENAI_API_KEY，使用本地规则引擎")

    def is_ready(self) -> bool:
        """检查RAG服务是否就绪（向量库已加载）"""
        if self.vector_store.vector_store is None:
            return self.vector_store.load_index()
        return True

    def query(self, question: str, user_info: Optional[Dict] = None,
              top_k: int = TOP_K) -> Dict:
        """
        RAG问答主流程

        Args:
            question: 用户问题
            user_info: 用户个人信息（可选，用于个性化回答）
            top_k: 检索的最相关文档数量

        Returns:
            {
                "answer": 回答文本,
                "sources": 引用来源列表,
                "method": "rag" 或 "rule"（使用了哪种方式）
            }
        """
        # 构建检索查询（如果用户有信息，融入查询）
        search_query = self._build_search_query(question, user_info)

        # 1. 向量检索
        docs = self.vector_store.retrieve(search_query, top_k=top_k)

        if not docs:
            # 没有检索到相关文档，使用规则引擎
            return self._rule_based_answer(question, user_info)

        # 2. 构建上下文
        context = self._build_context(docs)

        # 3. 生成回答
        if self.llm:
            return self._llm_answer(question, user_info, context, docs)
        else:
            # 没有配置大模型，用规则引擎组合检索结果
            return self._hybrid_answer(question, user_info, context, docs)

    def _build_search_query(self, question: str,
                            user_info: Optional[Dict]) -> str:
        """
        构建检索查询，融入用户信息
        """
        if not user_info:
            return question

        # 提取用户关键信息融入查询
        parts = [question]
        if user_info.get("major"):
            parts.append(f"专业:{user_info['major']}")
        if user_info.get("grade"):
            parts.append(f"年级:{user_info['grade']}")
        if user_info.get("gpa"):
            parts.append(f"绩点:{user_info['gpa']}")
        if user_info.get("goal"):
            parts.append(f"目标:{user_info['goal']}")

        return " ".join(parts)

    def _build_context(self, docs: List) -> str:
        """
        将检索结果组织为上下文文本
        """
        context_parts = []
        for idx, doc in enumerate(docs, 1):
            source = doc.metadata.get("source", "未知来源")
            doc_type = doc.metadata.get("doc_type", "未知类型")
            context_parts.append(
                f"[文档{idx} | 来源:{source} | 类型:{doc_type}]\n"
                f"{doc.page_content}"
            )
        return "\n\n".join(context_parts)

    def _llm_answer(self, question: str, user_info: Optional[Dict],
                    context: str, docs: List) -> Dict:
        """
        使用大模型生成回答
        """
        # 构建Prompt
        user_profile = self._format_user_info(user_info)

        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是"学途智导"的AI学业规划助手。

你的任务是根据知识库中的真实资料，为大学生提供个性化的学业规划和竞赛建议。

回答要求：
1. 必须基于知识库中的内容回答，如果知识库没有相关信息，如实说明
2. 结合学生的个人情况（专业、年级、绩点、目标）给出针对性建议
3. 回答要具体、可操作，不要泛泛而谈
4. 在回答末尾标注你参考的知识库来源"""),

            ("human", """学生信息：
{user_profile}

知识库相关内容：
{context}

学生问题：{question}

请用清晰、具体的方式回答，并在末尾标注引用来源。""")
        ])

        chain = prompt | self.llm
        response = chain.invoke({
            "user_profile": user_profile,
            "context": context,
            "question": question
        })

        # 构建来源列表
        sources = self._extract_sources(docs)

        return {
            "answer": response.content,
            "sources": sources,
            "method": "rag"
        }

    def _hybrid_answer(self, question: str, user_info: Optional[Dict],
                       context: str, docs: List) -> Dict:
        """
        降级方案：将检索结果组织成回答（不调用大模型）
        适用于未配置API Key的场景
        """
        sources = self._extract_sources(docs)

        # 组合检索结果为回答
        answer_parts = [
            "根据知识库中的相关资料，以下是与您问题相关的内容：\n\n"
        ]

        for idx, doc in enumerate(docs, 1):
            source = doc.metadata.get("source", "未知来源")
            answer_parts.append(
                f"### 参考{idx}（来源：{source}）\n"
                f"{doc.page_content}\n"
            )

        # 如果用户有信息，补充个性化提示
        if user_info:
            profile = self._format_user_info(user_info)
            answer_parts.append(
                f"\n> 以上内容已结合您的信息（{profile}）进行检索匹配。"
                f"如需更精准的个性化建议，请配置大模型API Key。"
            )

        return {
            "answer": "\n".join(answer_parts),
            "sources": sources,
            "method": "hybrid"
        }

    def _rule_based_answer(self, question: str,
                           user_info: Optional[Dict]) -> Dict:
        """
        本地规则引擎（最后降级方案）
        基于关键词匹配预设规则回答
        """
        # 预设的规则库
        rules = {
            "保研": "保研一般要求绩点达到3.0以上（部分学校要求3.5+）。"
                   "需要关注本校保研政策，通常包括成绩排名、竞赛获奖、"
                   "论文发表、社会实践等综合评价。建议从大二开始关注并准备。",
            "绩点": "绩点（GPA）是国内高校常用的成绩衡量指标，一般采用4.0制。"
                   "90分=4.0，85分=3.7，80分=3.0，75分=2.7，70分=2.0，60分=1.0。"
                   "GPA=Σ(课程绩点×学分)/Σ总学分。",
            "竞赛": "建议参加的竞赛包括：\n"
                   "1. 学科竞赛：数学建模、程序设计、电子设计等\n"
                   "2. 创新创业：挑战杯、互联网+、三创赛等\n"
                   "3. 专业技能：根据专业选择相关竞赛\n"
                   "建议从大二开始参加，选择1-2个重点突破。",
            "选课": "选课建议：\n"
                   "1. 必修课优先，确保不挂科\n"
                   "2. 适当选择感兴趣或对未来有帮助的选修课\n"
                   "3. 注意学分分布，避免某学期过重\n"
                   "4. 关注课程评价，避免'名师杀手'课",
            "考研": "考研准备建议：\n"
                   "1. 大三开始系统复习\n"
                   "2. 确定目标院校和专业，了解报录比\n"
                   "3. 英语、数学、专业课是重点\n"
                   "4. 关注目标院校的考研政策和导师信息",
        }

        # 关键词匹配
        answer = (
            "这个问题我暂时没有专业的答案。你可以问我关于保研、绩点、"
            "竞赛、选课、考研、实习等相关问题。"
        )

        for keyword, content in rules.items():
            if keyword in question:
                answer = content
                break

        return {
            "answer": answer,
            "sources": [],
            "method": "rule"
        }

    def _format_user_info(self, user_info: Optional[Dict]) -> str:
        """格式化用户信息为文本"""
        if not user_info:
            return "未提供个人信息"

        parts = []
        if user_info.get("name"):
            parts.append(f"姓名：{user_info['name']}")
        if user_info.get("major"):
            parts.append(f"专业：{user_info['major']}")
        if user_info.get("grade"):
            parts.append(f"年级：{user_info['grade']}")
        if user_info.get("gpa"):
            parts.append(f"绩点：{user_info['gpa']}")
        if user_info.get("goal"):
            parts.append(f"目标：{user_info['goal']}")

        return "，".join(parts) if parts else "未提供个人信息"

    def _extract_sources(self, docs: List) -> List[Dict]:
        """从检索结果中提取来源信息"""
        sources = []
        for doc in docs:
            sources.append({
                "source": doc.metadata.get("source", "未知"),
                "doc_type": doc.metadata.get("doc_type", "other"),
                "content_preview": doc.page_content[:200] + "..."
            })
        return sources


# 全局RAG服务实例
rag_service = RAGService()

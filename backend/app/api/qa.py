"""
AI问答相关API路由 - 基于RAG知识库
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional, List
from app.core.database import get_db
from app.core.auth import get_current_user_id
from app.models.models import QAHistory
from app.services.rag_service import rag_service
import json

router = APIRouter(prefix="/api/qa", tags=["AI问答"])


# ===== 数据模型 =====

class ChatMessage(BaseModel):
    role: str = Field(..., description="角色:user/assistant")
    content: str = Field(..., description="内容")


class QARequest(BaseModel):
    question: str = Field(..., min_length=1, description="用户问题")
    history: Optional[List[ChatMessage]] = Field(None, description="多轮对话上下文")


class QAResponse(BaseModel):
    answer: str
    sources: list
    method: str


# ===== 接口 =====

@router.post("/ask", response_model=QAResponse, summary="AI智能问答")
def ask_question(
    req: QARequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    基于RAG知识库的智能问答
    - 支持多轮对话（携带历史上下文）
    - 自动检索知识库相关内容
    - 调用大模型生成回答（未配置API Key时使用本地规则引擎）
    - 记录问答历史
    """
    history = [{"role": m.role, "content": m.content} for m in (req.history or [])]

    # 调用RAG服务
    result = rag_service.query(req.question, history=history)

    # 保存问答历史
    history = QAHistory(
        user_id=user_id,
        question=req.question,
        answer=result['answer'],
        sources=json.dumps(result.get('sources', []), ensure_ascii=False)
    )
    db.add(history)
    db.commit()

    return QAResponse(
        answer=result['answer'],
        sources=result.get('sources', []),
        method=result.get('method', 'unknown')
    )


@router.get("/history", summary="获取问答历史")
def get_history(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
    limit: int = 20
):
    """获取当前用户的问答历史（最新在前）"""
    records = db.query(QAHistory).filter(
        QAHistory.user_id == user_id
    ).order_by(QAHistory.created_at.desc()).limit(limit).all()

    return [{
        "id": r.id,
        "question": r.question,
        "answer": r.answer,
        "sources": json.loads(r.sources) if r.sources else [],
        "created_at": r.created_at.isoformat()
    } for r in records]


@router.delete("/history", summary="清空问答历史")
def clear_history(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """清空当前用户的问答历史"""
    db.query(QAHistory).filter(QAHistory.user_id == user_id).delete()
    db.commit()
    return {"message": "历史记录已清空"}

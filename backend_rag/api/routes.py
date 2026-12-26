"""
FastAPI 路由 - RAG问答与学业规划

说明：
- 提供两个核心接口：RAG问答、学业规划生成
- 使用Pydantic定义请求/响应模型
- 全局挂载RAG服务和规划服务
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List
import logging

from services.rag_service import rag_service
from services.planning_service import planning_service

logger = logging.getLogger(__name__)

router = APIRouter()


# ===== 数据模型 =====

class UserInfo(BaseModel):
    """用户个人信息"""
    name: Optional[str] = Field(None, description="姓名")
    major: Optional[str] = Field(None, description="专业")
    grade: Optional[int] = Field(None, ge=1, le=4, description="年级（1-4）")
    gpa: Optional[float] = Field(None, ge=0, le=4, description="当前绩点（0-4）")
    goal: Optional[str] = Field(None, description="目标（保研/考研/就业/留学）")


class AskRequest(BaseModel):
    """RAG问答请求"""
    question: str = Field(..., min_length=1, description="用户问题")
    user_info: Optional[UserInfo] = Field(None, description="用户个人信息（可选）")


class AskResponse(BaseModel):
    """RAG问答响应"""
    answer: str
    sources: List[dict]
    method: str


class PlanRequest(BaseModel):
    """学业规划请求"""
    user_info: UserInfo = Field(..., description="用户个人信息")


class CompetitionItem(BaseModel):
    """竞赛推荐项"""
    id: int
    name: str
    category: str
    level: str
    difficulty: int
    value: int
    team_size: str
    register_time: str
    competition_time: str
    description: str
    preparation: str
    match_score: int
    match_reason: str


class PlanResponse(BaseModel):
    """学业规划响应"""
    major: str
    grade: int
    current_stage: str
    focus_courses: List[str]
    skill_directions: List[str]
    major_advice: str
    goal_advice: str
    next_steps: List[str]
    competitions: List[CompetitionItem]


# ===== 接口 =====

@router.get("/", summary="服务信息")
def root():
    """服务根路径，返回API基本信息"""
    return {
        "name": "学途智导 RAG API",
        "version": "1.0.0",
        "description": "基于PDF知识库的AI学业规划与竞赛推荐服务",
        "endpoints": {
            "RAG问答": "/api/ask",
            "学业规划": "/api/plan"
        }
    }


@router.get("/api/health", summary="健康检查")
def health_check():
    """健康检查，确认向量库是否就绪"""
    ready = rag_service.is_ready()
    return {
        "status": "ok" if ready else "warning",
        "vector_store_ready": ready,
        "llm_configured": rag_service.llm is not None
    }


@router.post("/api/ask", response_model=AskResponse, summary="RAG智能问答")
def ask(req: AskRequest):
    """
    基于PDF知识库的RAG问答

    流程：
    1. 将问题+用户信息向量化
    2. 在向量库中检索最相关的文档片段
    3. （如果有大模型）用大模型结合检索结果生成回答
    4. （如果没有大模型）用规则引擎组合检索结果
    """
    user_info_dict = req.user_info.model_dump() if req.user_info else None

    try:
        result = rag_service.query(req.question, user_info=user_info_dict)
        return AskResponse(**result)
    except Exception as e:
        logger.error(f"RAG问答失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"问答失败: {str(e)}")


@router.post("/api/plan", response_model=PlanResponse, summary="生成学业规划")
def generate_plan(req: PlanRequest):
    """
    生成个性化学业规划

    根据用户的专业、年级、目标，返回：
    1. 学业路线（重点课程、技能方向）
    2. 竞赛推荐（按匹配度排序）
    3. 下一步行动建议
    """
    user_info_dict = req.user_info.model_dump()

    try:
        # 生成学业路线
        plan = planning_service.generate_academic_plan(user_info_dict)

        # 获取竞赛推荐
        competitions = planning_service.recommend_competitions(user_info_dict)

        return PlanResponse(
            **plan,
            competitions=[CompetitionItem(**comp) for comp in competitions]
        )
    except Exception as e:
        logger.error(f"规划生成失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"规划生成失败: {str(e)}")

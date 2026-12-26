"""
竞赛推荐相关API路由
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional
import re
from app.core.database import get_db
from app.core.auth import get_current_user_id
from app.models.models import User, Competition, PlanCompetition, Plan
from app.services.competition_service import competition_service

router = APIRouter(prefix="/api/competitions", tags=["竞赛推荐"])


def _extract_months(text: str) -> list[int]:
    """从报名时间文本中提取月份，如「每年9月」→[9]，「每年3月、11月」→[3,11]，「每年4-6月」→[4,5,6]"""
    if not text:
        return []
    months = set()
    # 处理 4-6月 形式的区间
    for m in re.finditer(r"(\d{1,2})\s*-\s*(\d{1,2})\s*月", text):
        a, b = int(m.group(1)), int(m.group(2))
        for i in range(a, b + 1):
            if 1 <= i <= 12:
                months.add(i)
    # 处理单独的 N月
    for m in re.finditer(r"(\d{1,2})\s*月", text):
        i = int(m.group(1))
        if 1 <= i <= 12:
            months.add(i)
    return sorted(months)


# ===== 数据模型 =====

class RecommendRequest(BaseModel):
    major: Optional[str] = Field(None, description="专业")
    grade: Optional[int] = Field(None, ge=1, le=4, description="年级")
    interest: Optional[str] = Field(None, description="兴趣方向")
    limit: int = Field(5, ge=1, le=20, description="返回数量")


# ===== 接口 =====

@router.post("/recommend", summary="推荐适合的竞赛")
def recommend(
    req: RecommendRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    推荐适合当前用户的竞赛
    - 优先使用用户填写的专业和年级
    - 如果没有填写，从用户信息中获取
    - 按匹配度排序返回
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    major = req.major or user.major
    grade = req.grade or user.grade
    interest = req.interest

    result = competition_service.recommend_competitions(
        db=db,
        major=major,
        grade=grade,
        interest=interest,
        limit=req.limit
    )

    return {"recommendations": result}


@router.get("/list", summary="获取竞赛库列表")
def get_all_competitions(
    db: Session = Depends(get_db),
    category: Optional[str] = None,
    level: Optional[str] = None,
    limit: int = 100
):
    """获取竞赛库中的所有竞赛（可按类别、级别筛选）"""
    query = db.query(Competition)
    if category:
        query = query.filter(Competition.category == category)
    if level:
        query = query.filter(Competition.level == level)

    competitions = query.order_by(Competition.value_score.desc()).limit(limit).all()

    return {"total": len(competitions), "competitions": [{
        "id": c.id,
        "name": c.name,
        "organizer": c.organizer,
        "level": c.level,
        "difficulty": c.difficulty,
        "value_score": c.value_score,
        "category": c.category,
        "related_majors": c.related_majors,
        "team_size": c.team_size,
        "register_time": c.register_time,
        "competition_time": c.competition_time,
        "description": c.description,
        "preparation_tips": c.preparation_tips,
        "award_rate": c.award_rate
    } for c in competitions]}


@router.get("/calendar", summary="获取竞赛日历")
def get_competition_calendar(db: Session = Depends(get_db)):
    """按报名月份整理竞赛，用于前端时间轴/日历展示"""
    competitions = db.query(Competition).order_by(Competition.value_score.desc()).all()

    items = []
    for c in competitions:
        months = _extract_months(c.register_time or "")
        items.append({
            "id": c.id,
            "name": c.name,
            "level": c.level,
            "value_score": c.value_score,
            "category": c.category,
            "team_size": c.team_size,
            "register_time": c.register_time,
            "competition_time": c.competition_time,
            "months": months,
        })

    # 按月份聚合
    by_month = {m: [] for m in range(1, 13)}
    for it in items:
        for m in it["months"]:
            by_month[m].append(it)

    month_list = [
        {"month": m, "label": f"{m}月", "competitions": by_month[m]}
        for m in range(1, 13)
        if by_month[m]
    ]

    return {"total": len(competitions), "by_month": month_list}


@router.get("/{comp_id}", summary="获取竞赛详情")
def get_competition_detail(
    comp_id: int,
    db: Session = Depends(get_db)
):
    """获取指定竞赛的详细信息"""
    comp = db.query(Competition).filter(Competition.id == comp_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="竞赛不存在")

    return {
        "id": comp.id,
        "name": comp.name,
        "organizer": comp.organizer,
        "level": comp.level,
        "difficulty": comp.difficulty,
        "value_score": comp.value_score,
        "category": comp.category,
        "related_majors": comp.related_majors,
        "min_grade": comp.min_grade,
        "max_grade": comp.max_grade,
        "team_size": comp.team_size,
        "register_time": comp.register_time,
        "competition_time": comp.competition_time,
        "description": comp.description,
        "preparation_tips": comp.preparation_tips,
        "award_rate": comp.award_rate,
        "participants": comp.participants
    }

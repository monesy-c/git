"""
学业规划相关API路由
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from app.core.database import get_db
from app.core.auth import get_current_user_id
from app.models.models import User, Profile, Plan, PlanCompetition, Goal, UserCourse
from app.services.competition_service import competition_service
from app.services.analysis_service import generate_risk_warnings
import json

router = APIRouter(prefix="/api/plans", tags=["学业规划"])


# ===== 接口 =====

@router.post("/generate", summary="生成学业规划")
def generate_plan(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    生成个性化学业规划
    - 结合用户专业、年级、GPA、目标
    - 生成分学期规划、竞赛推荐、风险提醒
    """
    user = db.query(User).filter(User.id == user_id).first()
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    courses = db.query(UserCourse).filter(UserCourse.user_id == user_id).all()

    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 获取竞赛推荐
    competitions = competition_service.recommend_competitions(
        db=db,
        major=user.major,
        grade=user.grade,
        limit=5
    )

    # 目标差距分析
    target_gpa = None
    goals = db.query(Goal).filter(Goal.user_id == user_id, Goal.is_active == True).all()  # noqa: E712
    for g in goals:
        if g.target_gpa:
            target_gpa = g.target_gpa
            break
    if target_gpa is None and profile and profile.post_grad_plan == "保研":
        target_gpa = 3.5

    gap_analysis = None
    if profile and profile.gpa is not None and target_gpa:
        current = profile.gpa
        remaining = (profile.required_credits - profile.total_credits) if profile and profile.required_credits else 0
        if remaining > 0:
            required_avg = round((target_gpa * (profile.total_credits + remaining) - current * profile.total_credits) / remaining, 2)
        else:
            required_avg = current
        gap_analysis = {
            "current_gpa": current,
            "target_gpa": target_gpa,
            "gap": round(target_gpa - current, 2),
            "remaining_credits": remaining,
            "required_avg_gpa": required_avg,
            "is_achievable": required_avg <= 4.0,
            "message": (
                f"距目标GPA {target_gpa} 还差 {target_gpa - current:.2f}，"
                f"剩余 {remaining} 学分平均需达到 {required_avg} 绩点"
            )
        }

    # 生成规划内容（JSON格式）
    plan_content = {
        "user_info": {
            "name": user.nickname,
            "major": user.major,
            "grade": user.grade,
            "school": user.school
        },
        "current_status": {
            "gpa": profile.gpa if profile and profile.gpa else "未录入",
            "total_credits": profile.total_credits if profile and profile.total_credits else 0,
            "remaining_credits": (profile.required_credits - profile.total_credits)
            if profile and profile.required_credits else 0
        },
        "gap_analysis": gap_analysis,
        "semester_plans": _generate_semester_plans(user),
        "competition_recommendations": competitions,
        "risk_warnings": generate_risk_warnings(user, profile, courses)
    }

    # 保存规划到数据库
    plan = Plan(
        user_id=user_id,
        title=f"{user.nickname}的学业规划",
        content=json.dumps(plan_content, ensure_ascii=False),
        semester=f"{user.grade}年级",
        target_gpa=profile.gpa if profile and profile.gpa else None,
        risk_warnings=json.dumps(plan_content['risk_warnings'], ensure_ascii=False)
    )
    db.add(plan)
    db.commit()
    db.refresh(plan)

    return {
        "plan_id": plan.id,
        "title": plan.title,
        "content": plan_content
    }


@router.get("/list", summary="获取规划列表")
def get_plans(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """获取当前用户的所有规划"""
    plans = db.query(Plan).filter(Plan.user_id == user_id).order_by(
        Plan.created_at.desc()
    ).all()

    return [{
        "id": p.id,
        "title": p.title,
        "semester": p.semester,
        "target_gpa": p.target_gpa,
        "created_at": p.created_at.isoformat(),
        "updated_at": p.updated_at.isoformat()
    } for p in plans]


@router.get("/{plan_id}", summary="获取规划详情")
def get_plan_detail(
    plan_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """获取指定规划的详细内容"""
    plan = db.query(Plan).filter(
        Plan.id == plan_id,
        Plan.user_id == user_id
    ).first()
    if not plan:
        raise HTTPException(status_code=404, detail="规划不存在")

    return {
        "id": plan.id,
        "title": plan.title,
        "content": json.loads(plan.content) if plan.content else {},
        "risk_warnings": json.loads(plan.risk_warnings) if plan.risk_warnings else [],
        "created_at": plan.created_at.isoformat(),
        "updated_at": plan.updated_at.isoformat()
    }


# ===== 辅助函数 =====

def _generate_semester_plans(user: User) -> list[dict]:
    """根据年级生成学期规划"""
    plans = []
    current_grade = user.grade

    for grade in range(current_grade, 5):
        if grade == 4:
            # 大四：毕业准备
            plans.append({
                "grade": "大四",
                "semester": "秋季学期",
                "focus": "考研冲刺 / 秋招准备 / 毕业论文",
                "key_tasks": [
                    "完成毕业论文选题和开题",
                    "考研学生全力冲刺复习",
                    "找工作的学生参加秋招",
                    "完成所有必修学分"
                ]
            })
            plans.append({
                "grade": "大四",
                "semester": "春季学期",
                "focus": "毕业 / 考研复试 / 春招",
                "key_tasks": [
                    "完成毕业论文答辩",
                    "考研复试准备",
                    "春招补录",
                    "办理毕业手续"
                ]
            })
        else:
            # 大二/大三
            semester_names = ["秋季学期", "春季学期"]
            for sem in semester_names:
                focus = {
                    "秋季学期": f"{grade}核心课程学习 + 专业技能提升",
                    "春季学期": f"{grade}课程巩固 + 竞赛/实习准备"
                }
                plans.append({
                    "grade": {1: "大一", 2: "大二", 3: "大三"}.get(grade, ""),
                    "semester": sem,
                    "focus": focus.get(sem, ""),
                    "key_tasks": [
                        "完成本学期核心课程学习，保持绩点",
                        "参加至少1项专业相关竞赛或活动",
                        "关注实习机会，积累实践经验",
                        "定期更新学业进度"
                    ]
                })

    return plans



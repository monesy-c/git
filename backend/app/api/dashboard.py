"""
学业数据看板 API

聚合返回：绩点、学分进度、绩点趋势、成绩分布、目标差距、风险提醒、推荐竞赛
供前端 ECharts 可视化看板使用
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_user_id
from app.models.models import User, Profile, UserCourse, Goal, Competition
from app.services.analysis_service import (
    compute_gpa_trend, grade_distribution, credit_progress, generate_risk_warnings
)

router = APIRouter(prefix="/api/dashboard", tags=["数据看板"])


@router.get("/overview", summary="获取学业数据看板")
def overview(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """聚合当前用户的学业数据，供看板可视化"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"detail": "用户不存在"}

    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    courses = db.query(UserCourse).filter(UserCourse.user_id == user_id).all()
    goals = db.query(Goal).filter(Goal.user_id == user_id, Goal.is_active == True).all()  # noqa: E712

    # 学分进度
    progress = credit_progress(profile)

    # 绩点趋势
    gpa_trend = compute_gpa_trend(courses)

    # 成绩分布
    distribution = grade_distribution(courses)

    # 风险提醒
    warnings = generate_risk_warnings(user, profile, courses)

    # 目标差距分析
    target_gpa = None
    if goals:
        for g in goals:
            if g.target_gpa:
                target_gpa = g.target_gpa
                break
    if target_gpa is None and profile and profile.post_grad_plan == "保研":
        target_gpa = 3.5  # 保研默认目标

    gap_analysis = None
    if profile and profile.gpa is not None and target_gpa:
        current = profile.gpa
        remaining = progress["remaining_credits"]
        gap = round(target_gpa - current, 2)
        # 反推剩余课程所需平均绩点
        total = current_credits = profile.total_credits or 0
        if remaining > 0:
            required_avg = round((target_gpa * (total + remaining) - current * total) / remaining, 2)
        else:
            required_avg = current
        gap_analysis = {
            "current_gpa": current,
            "target_gpa": target_gpa,
            "gap": gap,
            "remaining_credits": remaining,
            "required_avg_gpa": required_avg,
            "is_achievable": required_avg <= 4.0,
            "message": (
                f"距目标GPA {target_gpa} 还差 {gap:.2f}，"
                f"剩余 {remaining} 学分平均需达到 {required_avg} 绩点"
            )
        }

    # 推荐关注竞赛（取含金量最高的几项）
    top_competitions = (
        db.query(Competition)
        .order_by(Competition.value_score.desc(), Competition.id.asc())
        .limit(5)
        .all()
    )

    return {
        "user": {
            "id": user.id,
            "nickname": user.nickname,
            "student_id": user.student_id,
            "school": user.school,
            "major": user.major,
            "grade": user.grade,
            "class_name": user.class_name,
        },
        "profile": {
            "gpa": profile.gpa if profile else None,
            "post_grad_plan": profile.post_grad_plan if profile else None,
            "target_school": profile.target_school if profile else None,
            "interest_area": profile.interest_area if profile else None,
        },
        "progress": progress,
        "gpa_trend": gpa_trend,
        "grade_distribution": distribution,
        "warnings": warnings,
        "gap_analysis": gap_analysis,
        "course_count": len(courses),
        "goal_count": len(goals),
        "top_competitions": [{
            "id": c.id,
            "name": c.name,
            "level": c.level,
            "value_score": c.value_score,
            "category": c.category,
            "register_time": c.register_time,
            "team_size": c.team_size,
        } for c in top_competitions],
    }

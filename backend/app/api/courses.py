"""
课程与绩点相关API路由
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional
from app.core.database import get_db
from app.core.auth import get_current_user_id
from app.models.models import UserCourse, Course, Profile
from app.services.gpa_calculator import calculate_gpa, estimate_required_scores, score_to_gpa

router = APIRouter(prefix="/api/courses", tags=["课程绩点"])


# ===== 数据模型 =====

class CourseScoreRequest(BaseModel):
    """录入单门课程成绩"""
    course_name: str = Field(..., description="课程名称")
    credits: float = Field(..., ge=0.5, description="学分")
    score: float = Field(..., ge=0, le=100, description="百分制成绩")
    semester: Optional[str] = Field(None, description="学期")


class CourseBatchRequest(BaseModel):
    """批量录入课程成绩"""
    courses: list[CourseScoreRequest]


class GPATargetRequest(BaseModel):
    """绩点目标测算"""
    target_gpa: float = Field(..., ge=0, le=4, description="目标GPA")
    remaining_credits: float = Field(..., ge=0, description="剩余学分")


# ===== 接口 =====

@router.post("/add", summary="录入单门课程成绩")
def add_course(
    req: CourseScoreRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """录入一门课程的成绩，自动计算绩点"""
    gpa_points, grade = score_to_gpa(req.score)

    # 尝试匹配课程库
    course = db.query(Course).filter(Course.name == req.course_name).first()
    course_id = course.id if course else None

    record = UserCourse(
        user_id=user_id,
        course_id=course_id,
        course_name=req.course_name,
        credits=req.credits,
        score=req.score,
        grade_level=grade,
        gpa_points=gpa_points,
        semester=req.semester
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    # 同步更新Profile中的GPA和学分，保证数据看板准确
    user_courses = db.query(UserCourse).filter(UserCourse.user_id == user_id).all()
    gpa_data = calculate_gpa([{"score": c.score, "credits": c.credits} for c in user_courses])
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    if profile:
        profile.gpa = gpa_data['gpa']
        profile.total_credits = gpa_data['total_credits']
        db.commit()

    return {
        "id": record.id,
        "course_name": record.course_name,
        "score": record.score,
        "grade": grade,
        "gpa_points": gpa_points,
        "semester": record.semester,
        "message": "成绩录入成功"
    }


@router.post("/batch", summary="批量录入课程成绩")
def batch_add_courses(
    req: CourseBatchRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """批量录入课程成绩，返回最新GPA"""
    added = []
    for item in req.courses:
        gpa_points, grade = score_to_gpa(item.score)
        record = UserCourse(
            user_id=user_id,
            course_name=item.course_name,
            credits=item.credits,
            score=item.score,
            grade_level=grade,
            gpa_points=gpa_points,
            semester=item.semester
        )
        db.add(record)
        added.append({
            "course_name": item.course_name,
            "score": item.score,
            "grade": grade,
            "gpa_points": gpa_points,
            "semester": item.semester
        })
    db.commit()

    # 计算最新GPA
    user_courses = db.query(UserCourse).filter(UserCourse.user_id == user_id).all()
    gpa_data = calculate_gpa([{"score": c.score, "credits": c.credits} for c in user_courses])

    # 更新Profile中的GPA和学分
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    if profile:
        profile.gpa = gpa_data['gpa']
        profile.total_credits = gpa_data['total_credits']
        db.commit()

    return {
        "added_count": len(added),
        "added": added,
        "current_gpa": gpa_data['gpa'],
        "total_credits": gpa_data['total_credits']
    }


@router.get("/list", summary="获取用户所有课程成绩")
def get_courses(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """获取当前用户的所有课程成绩和GPA"""
    records = db.query(UserCourse).filter(UserCourse.user_id == user_id).all()
    gpa_data = calculate_gpa([{"score": r.score, "credits": r.credits} for r in records])

    return {
        "courses": [{
            "id": r.id,
            "course_name": r.course_name,
            "credits": r.credits,
            "score": r.score,
            "grade": r.grade_level,
            "gpa_points": r.gpa_points,
            "semester": r.semester
        } for r in records],
        "gpa": gpa_data['gpa'],
        "total_credits": gpa_data['total_credits'],
        "details": gpa_data['details']
    }


@router.delete("/{course_id}", summary="删除课程成绩")
def delete_course(
    course_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """删除一条课程成绩记录"""
    record = db.query(UserCourse).filter(
        UserCourse.id == course_id,
        UserCourse.user_id == user_id
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="课程记录不存在")

    db.delete(record)
    db.commit()

    # 重新计算GPA
    records = db.query(UserCourse).filter(UserCourse.user_id == user_id).all()
    gpa_data = calculate_gpa([{"score": r.score, "credits": r.credits} for r in records])
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    if profile:
        profile.gpa = gpa_data['gpa']
        profile.total_credits = gpa_data['total_credits']
        db.commit()

    return {"message": "删除成功", "current_gpa": gpa_data['gpa']}


@router.post("/gpa/target", summary="绩点目标测算")
def gpa_target(
    req: GPATargetRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    测算达到目标GPA所需的成绩
    返回：需要的剩余课程平均绩点、对应的百分制平均分、是否可行
    """
    # 获取当前GPA和学分
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    if not profile or not profile.gpa:
        raise HTTPException(status_code=400, detail="请先录入成绩，系统将自动计算GPA")

    current_gpa = profile.gpa
    current_credits = profile.total_credits or 0

    result = estimate_required_scores(
        current_gpa=current_gpa,
        current_credits=current_credits,
        target_gpa=req.target_gpa,
        remaining_credits=req.remaining_credits
    )

    return result

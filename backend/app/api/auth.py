"""
用户相关API路由
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional
from app.core.database import get_db
from app.core.auth import (
    hash_password, verify_password,
    create_access_token, get_current_user_id
)
from app.models.models import User, Profile, Goal
from datetime import datetime

router = APIRouter(prefix="/api/auth", tags=["认证"])


# ===== 数据模型 =====

class RegisterRequest(BaseModel):
    student_id: str = Field(..., description="学号")
    password: str = Field(..., min_length=6, description="密码（至少6位）")
    nickname: str = Field(..., description="昵称")
    school: str = Field(..., description="学校")
    major: str = Field(..., description="专业")
    grade: int = Field(..., ge=1, le=4, description="年级1-4")
    class_name: Optional[str] = Field(None, description="班级")


class LoginRequest(BaseModel):
    student_id: str = Field(..., description="学号")
    password: str = Field(..., description="密码")


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    nickname: str
    school: str
    major: str
    grade: int


class ProfileRequest(BaseModel):
    gpa: Optional[float] = None
    total_credits: Optional[float] = None
    required_credits: Optional[float] = None
    post_grad_plan: Optional[str] = None
    target_school: Optional[str] = None
    target_major: Optional[str] = None
    interest_area: Optional[str] = None
    skills: Optional[str] = None
    bio: Optional[str] = None


class GoalRequest(BaseModel):
    type: str
    description: Optional[str] = None
    target_gpa: Optional[float] = None
    target_competitions: Optional[str] = None
    target_school: Optional[str] = None
    priority: Optional[int] = Field(3, ge=1, le=5)


# ===== 接口 =====

@router.post("/register", response_model=LoginResponse, summary="用户注册")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    """
    注册新用户
    - 学号唯一
    - 密码bcrypt加密存储
    - 注册成功后自动返回JWT令牌
    """
    # 检查学号是否已存在
    existing = db.query(User).filter(User.student_id == req.student_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="该学号已注册")

    # 创建用户
    user = User(
        student_id=req.student_id,
        password=hash_password(req.password),
        nickname=req.nickname,
        school=req.school,
        major=req.major,
        grade=req.grade,
        class_name=req.class_name
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # 自动创建空Profile
    profile = Profile(user_id=user.id)
    db.add(profile)
    db.commit()

    # 生成JWT令牌
    token = create_access_token(data={"user_id": user.id})

    return LoginResponse(
        access_token=token,
        user_id=user.id,
        nickname=user.nickname,
        school=user.school,
        major=user.major,
        grade=user.grade
    )


@router.post("/login", response_model=LoginResponse, summary="用户登录")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    """
    用户登录
    - 验证学号和密码
    - 返回JWT令牌
    """
    user = db.query(User).filter(User.student_id == req.student_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    if not verify_password(req.password, user.password):
        raise HTTPException(status_code=401, detail="密码错误")

    token = create_access_token(data={"user_id": user.id})

    return LoginResponse(
        access_token=token,
        user_id=user.id,
        nickname=user.nickname,
        school=user.school,
        major=user.major,
        grade=user.grade
    )


@router.get("/me", summary="获取当前用户信息")
def get_me(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """获取当前登录用户的详细信息（含Profile）"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    profile = db.query(Profile).filter(Profile.user_id == user_id).first()

    return {
        "id": user.id,
        "student_id": user.student_id,
        "nickname": user.nickname,
        "school": user.school,
        "major": user.major,
        "grade": user.grade,
        "class_name": user.class_name,
        "profile": {
            "gpa": profile.gpa if profile else None,
            "total_credits": profile.total_credits if profile else None,
            "required_credits": profile.required_credits if profile else 160,
            "post_grad_plan": profile.post_grad_plan if profile else None,
            "target_school": profile.target_school if profile else None,
            "target_major": profile.target_major if profile else None,
            "interest_area": profile.interest_area if profile else None,
            "skills": profile.skills if profile else None,
            "bio": profile.bio if profile else None
        }
    }


@router.put("/profile", summary="更新个人扩展信息")
def update_profile(
    req: ProfileRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """更新用户的学业信息（GPA、学分、目标等）"""
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    if not profile:
        profile = Profile(user_id=user_id)
        db.add(profile)

    # 更新字段（只更新非None的字段）
    update_data = req.model_dump(exclude_none=True)
    for key, value in update_data.items():
        setattr(profile, key, value)

    db.commit()
    db.refresh(profile)

    return {"message": "信息更新成功", "profile": {
        "gpa": profile.gpa,
        "total_credits": profile.total_credits,
        "post_grad_plan": profile.post_grad_plan
    }}


@router.post("/goals", summary="创建目标")
def create_goal(
    req: GoalRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """创建学业目标"""
    goal = Goal(
        user_id=user_id,
        type=req.type,
        description=req.description,
        target_gpa=req.target_gpa,
        target_competitions=req.target_competitions,
        target_school=req.target_school,
        priority=req.priority
    )
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return {"id": goal.id, "message": "目标创建成功"}


@router.get("/goals", summary="获取目标列表")
def get_goals(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """获取当前用户的所有目标"""
    goals = db.query(Goal).filter(Goal.user_id == user_id).all()
    return [{
        "id": g.id,
        "type": g.type,
        "description": g.description,
        "target_gpa": g.target_gpa,
        "target_school": g.target_school,
        "priority": g.priority,
        "is_active": g.is_active
    } for g in goals]

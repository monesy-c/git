"""
组队匹配 API

- 发布组队招募
- 浏览招募广场（支持筛选）
- 管理我的招募（关闭/删除）
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional
from app.core.database import get_db
from app.core.auth import get_current_user_id
from app.models.models import User, TeamRecruit

router = APIRouter(prefix="/api/team", tags=["组队匹配"])


# ===== 数据模型 =====

class RecruitRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=200, description="招募标题")
    competition_name: Optional[str] = Field(None, description="目标竞赛")
    category: Optional[str] = Field(None, description="方向类别")
    description: Optional[str] = Field(None, description="招募描述")
    need_count: int = Field(1, ge=1, le=20, description="需要人数")
    skills: Optional[str] = Field(None, description="技能要求")
    contact: Optional[str] = Field(None, description="联系方式")


# ===== 接口 =====

@router.post("/recruit", summary="发布组队招募")
def create_recruit(
    req: RecruitRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """发布一条组队招募信息"""
    recruit = TeamRecruit(
        user_id=user_id,
        title=req.title,
        competition_name=req.competition_name,
        category=req.category,
        description=req.description,
        need_count=req.need_count,
        skills=req.skills,
        contact=req.contact,
        status="open"
    )
    db.add(recruit)
    db.commit()
    db.refresh(recruit)
    return {"id": recruit.id, "message": "发布成功"}


@router.get("/recruits", summary="获取招募广场")
def list_recruits(
    db: Session = Depends(get_db),
    category: Optional[str] = None,
    keyword: Optional[str] = None,
    limit: int = 100
):
    """获取所有开放中的招募信息"""
    query = db.query(TeamRecruit).filter(TeamRecruit.status == "open")
    if category:
        query = query.filter(TeamRecruit.category == category)
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(
            TeamRecruit.title.like(like) | TeamRecruit.competition_name.like(like)
        )

    recruits = query.order_by(TeamRecruit.created_at.desc()).limit(limit).all()

    result = []
    for r in recruits:
        owner = db.query(User).filter(User.id == r.user_id).first()
        result.append({
            "id": r.id,
            "title": r.title,
            "competition_name": r.competition_name,
            "category": r.category,
            "description": r.description,
            "need_count": r.need_count,
            "skills": r.skills,
            "contact": r.contact,
            "status": r.status,
            "created_at": r.created_at.isoformat(),
            "owner": {
                "nickname": owner.nickname if owner else "匿名",
                "major": owner.major if owner else "",
                "grade": owner.grade if owner else None,
            }
        })

    return {"total": len(result), "recruits": result}


@router.get("/my", summary="获取我的招募")
def my_recruits(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """获取当前用户发布的招募信息"""
    recruits = db.query(TeamRecruit).filter(
        TeamRecruit.user_id == user_id
    ).order_by(TeamRecruit.created_at.desc()).all()

    return [{
        "id": r.id,
        "title": r.title,
        "competition_name": r.competition_name,
        "category": r.category,
        "description": r.description,
        "need_count": r.need_count,
        "skills": r.skills,
        "contact": r.contact,
        "status": r.status,
        "created_at": r.created_at.isoformat(),
    } for r in recruits]


@router.post("/{recruit_id}/close", summary="关闭招募")
def close_recruit(
    recruit_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """关闭自己发布的招募"""
    recruit = db.query(TeamRecruit).filter(
        TeamRecruit.id == recruit_id,
        TeamRecruit.user_id == user_id
    ).first()
    if not recruit:
        raise HTTPException(status_code=404, detail="招募信息不存在")

    recruit.status = "closed"
    db.commit()
    return {"message": "招募已关闭"}


@router.delete("/{recruit_id}", summary="删除招募")
def delete_recruit(
    recruit_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """删除自己发布的招募"""
    recruit = db.query(TeamRecruit).filter(
        TeamRecruit.id == recruit_id,
        TeamRecruit.user_id == user_id
    ).first()
    if not recruit:
        raise HTTPException(status_code=404, detail="招募信息不存在")

    db.delete(recruit)
    db.commit()
    return {"message": "删除成功"}

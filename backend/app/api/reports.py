"""
学业报告相关API路由
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_user_id
from app.models.models import Report, Plan, User, Profile
import json

router = APIRouter(prefix="/api/reports", tags=["学业报告"])


@router.post("/generate", summary="生成学业报告")
def generate_report(
    plan_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    基于指定规划生成学业报告（HTML格式）
    """
    plan = db.query(Plan).filter(
        Plan.id == plan_id,
        Plan.user_id == user_id
    ).first()
    if not plan:
        raise HTTPException(status_code=404, detail="规划不存在")

    plan_content = json.loads(plan.content) if plan.content else {}

    # 生成HTML报告
    html = _generate_html_report(plan_content, plan)

    # 保存报告
    report = Report(
        user_id=user_id,
        plan_id=plan_id,
        title=f"{plan.title}-学业报告",
        content=html,
        format="html"
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return {
        "report_id": report.id,
        "title": report.title,
        "html": html
    }


@router.get("/list", summary="获取报告列表")
def get_reports(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """获取当前用户的所有报告"""
    reports = db.query(Report).filter(Report.user_id == user_id).order_by(
        Report.created_at.desc()
    ).all()

    return [{
        "id": r.id,
        "title": r.title,
        "format": r.format,
        "created_at": r.created_at.isoformat()
    } for r in reports]


@router.get("/{report_id}", summary="获取报告详情")
def get_report_detail(
    report_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """获取指定报告的HTML内容"""
    report = db.query(Report).filter(
        Report.id == report_id,
        Report.user_id == user_id
    ).first()
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")

    return {
        "id": report.id,
        "title": report.title,
        "content": report.content,
        "format": report.format,
        "created_at": report.created_at.isoformat()
    }


# ===== 辅助函数 =====

def _generate_html_report(content: dict, plan: Plan) -> str:
    """生成HTML格式的学业报告"""
    user_info = content.get("user_info", {})
    current_status = content.get("current_status", {})
    semester_plans = content.get("semester_plans", [])
    competitions = content.get("competition_recommendations", [])
    risk_warnings = content.get("risk_warnings", [])

    # 生成学期计划HTML
    plans_html = ""
    for p in semester_plans:
        tasks_html = "".join([f"<li>{t}</li>" for t in p.get("key_tasks", [])])
        plans_html += f"""
        <div class="plan-item">
            <h4>{p.get('grade')} - {p.get('semester')}</h4>
            <p class="focus">{p.get('focus')}</p>
            <ul>{tasks_html}</ul>
        </div>
        """

    # 生成竞赛推荐HTML
    comp_html = ""
    for c in competitions[:3]:
        comp_html += f"""
        <div class="comp-item">
            <h4>{c.get('name')} <span class="match-score">匹配度{c.get('match_score', 0)}</span></h4>
            <p>级别: {c.get('level')} | 含金量: {c.get('value_score')}/5</p>
            <p>{c.get('description', '')[:100]}...</p>
        </div>
        """

    # 生成风险提醒HTML
    risk_html = ""
    for w in risk_warnings:
        risk_html += f"""
        <div class="risk-item level-{w.get('level')}">
            <strong>[{w.get('type')}]</strong> {w.get('message')}
        </div>
        """

    # 组装完整HTML
    html = f"""
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <title>{plan.title} - 学业报告</title>
        <style>
            body {{ font-family: 'Microsoft YaHei', sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; color: #333; }}
            h1 {{ color: #1a73e8; border-bottom: 2px solid #1a73e8; padding-bottom: 10px; }}
            h2 {{ color: #1a73e8; margin-top: 30px; }}
            .info-box {{ background: #f8f9fa; padding: 15px; border-radius: 8px; margin: 10px 0; }}
            .plan-item {{ background: #fff; border-left: 4px solid #1a73e8; padding: 10px 15px; margin: 10px 0; }}
            .comp-item {{ background: #fff; border: 1px solid #e0e0e0; padding: 10px 15px; margin: 5px 0; }}
            .risk-item {{ padding: 10px; margin: 5px 0; border-radius: 4px; }}
            .risk-item.level-高 {{ background: #ffebee; color: #c62828; }}
            .risk-item.level-中 {{ background: #fff3e0; color: #ef6c00; }}
            .risk-item.level-低 {{ background: #e8f5e9; color: #2e7d32; }}
            .match-score {{ background: #1a73e8; color: white; padding: 2px 8px; border-radius: 10px; font-size: 12px; }}
            ul {{ line-height: 1.8; }}
        </style>
    </head>
    <body>
        <h1>{plan.title}</h1>

        <h2>一、基本信息</h2>
        <div class="info-box">
            <p><strong>姓名:</strong> {user_info.get('name', '')}</p>
            <p><strong>学校:</strong> {user_info.get('school', '')}</p>
            <p><strong>专业:</strong> {user_info.get('major', '')}</p>
            <p><strong>年级:</strong> {user_info.get('grade', '')}</p>
        </div>

        <h2>二、学业现状</h2>
        <div class="info-box">
            <p><strong>当前GPA:</strong> {current_status.get('gpa', '未录入')}</p>
            <p><strong>已修学分:</strong> {current_status.get('total_credits', 0)}</p>
            <p><strong>剩余学分:</strong> {current_status.get('remaining_credits', 0)}</p>
        </div>

        <h2>三、分学期规划</h2>
        {plans_html}

        <h2>四、竞赛推荐</h2>
        {comp_html}

        <h2>五、风险提醒</h2>
        {risk_html}

        <p style="margin-top: 50px; color: #999; font-size: 12px;">
            报告生成时间: {plan.created_at.strftime('%Y-%m-%d %H:%M')} | 学途智导
        </p>
    </body>
    </html>
    """

    return html

"""
学业数据分析服务

说明：
- 提供数据看板与学业规划共用的分析函数
- 包括：绩点趋势、成绩分布、学分进度、风险预警
"""

from typing import Optional
from app.models.models import User, Profile, UserCourse


def compute_gpa_trend(courses: list[UserCourse]) -> list[dict]:
    """
    按学期计算绩点趋势
    返回：[{'semester': '第1学期', 'gpa': 3.4, 'credits': 20.0, 'count': 5}, ...]
    无学期的课程归入「未分类」桶
    """
    if not courses:
        return []

    buckets = {}
    for c in courses:
        key = c.semester or "未分类"
        if key not in buckets:
            buckets[key] = {"credits": 0.0, "weighted": 0.0, "count": 0}
        buckets[key]["credits"] += c.credits or 0
        buckets[key]["weighted"] += (c.gpa_points or 0) * (c.credits or 0)
        buckets[key]["count"] += 1

    # 学期排序：优先按“第N学期”中的数字，其余按出现顺序
    def sort_key(item):
        sem = item[0]
        digits = "".join(ch for ch in sem if ch.isdigit())
        return (0, int(digits)) if digits else (1, sem)

    result = []
    for sem, v in sorted(buckets.items(), key=sort_key):
        result.append({
            "semester": sem,
            "gpa": round(v["weighted"] / v["credits"], 2) if v["credits"] else 0.0,
            "credits": round(v["credits"], 1),
            "count": v["count"]
        })
    return result


def grade_distribution(courses: list[UserCourse]) -> list[dict]:
    """成绩等级分布（A/B/C/D/F），用于饼图"""
    levels = {"A": 0, "B": 0, "C": 0, "D": 0, "F": 0}
    for c in courses:
        grade = (c.grade_level or "F")[0]  # 取首字母：A-/B+ → A/B
        if grade in levels:
            levels[grade] += 1
        else:
            levels["F"] += 1

    order = ["A", "B", "C", "D", "F"]
    return [{"name": g, "value": levels[g]} for g in order if levels[g] > 0]


def credit_progress(profile: Optional[Profile]) -> dict:
    """学分进度与毕业要求达成度"""
    total = profile.total_credits if profile and profile.total_credits else 0.0
    required = profile.required_credits if profile and profile.required_credits else 160.0
    remaining = max(required - total, 0.0)
    pct = round(total / required * 100, 1) if required > 0 else 0.0
    return {
        "total_credits": round(total, 1),
        "required_credits": round(required, 1),
        "remaining_credits": round(remaining, 1),
        "progress_pct": pct,
        "attainment_pct": pct,
    }


def generate_risk_warnings(
    user: User,
    profile: Optional[Profile],
    courses: list[UserCourse],
) -> list[dict]:
    """生成学业风险提醒（供数据看板与学业规划共用）"""
    warnings = []

    # 绩点风险
    if profile and profile.gpa is not None:
        if profile.gpa < 2.0:
            warnings.append({
                "type": "绩点预警",
                "level": "高",
                "message": f"当前GPA为{profile.gpa}，低于2.0，可能影响毕业和保研资格，建议立即制定提升计划"
            })
        elif profile.gpa < 2.5:
            warnings.append({
                "type": "绩点提醒",
                "level": "中",
                "message": f"当前GPA为{profile.gpa}，建议提升到3.0以上以增加保研/就业竞争力"
            })

    # 挂科风险
    failed = [c for c in courses if c.score is not None and c.score < 60]
    if failed:
        warnings.append({
            "type": "挂科提醒",
            "level": "高",
            "message": f"共有{len(failed)}门课程低于60分，需尽快报名重修"
        })

    # 学分风险
    if profile and profile.total_credits is not None:
        remaining = profile.required_credits - profile.total_credits if profile.required_credits else 0
        if user.grade and remaining > 60:
            warnings.append({
                "type": "学分提醒",
                "level": "中",
                "message": f"已完成{profile.total_credits}学分，距毕业要求{profile.required_credits}学分还有{remaining}学分差距较大"
            })

    # 年级风险
    if user.grade and user.grade >= 3:
        warnings.append({
            "type": "时间提醒",
            "level": "中",
            "message": f"已{user.grade}年级，距离毕业时间有限，建议尽快确定毕业去向（保研/考研/就业）并开始准备"
        })

    if not warnings:
        warnings.append({
            "type": "正常",
            "level": "低",
            "message": "当前学业状态良好，请继续保持"
        })

    return warnings

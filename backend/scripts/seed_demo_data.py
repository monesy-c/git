# -*- coding: utf-8 -*-
"""
演示数据填充脚本（可重复运行，幂等）

作用：给现有账号灌入一套真实、自洽的学业数据，方便课堂/答辩展示：
- 课程成绩（多学期，用于绩点趋势、成绩分布）
- Profile（GPA、学分、毕业去向、目标院校等）
- 目标（保研/考研/竞赛）
- 组队招募（组队匹配板块）

运行：python scripts/seed_demo_data.py
"""

import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal
from app.models.models import User, Profile, UserCourse, Goal, TeamRecruit
from app.services.gpa_calculator import score_to_gpa, calculate_gpa

db = SessionLocal()


def seed_user(user_id, courses, profile_updates, goals, recruits=None):
    """清空并重建某账号的课程/目标/招募，同步 GPA 与学分"""
    # 清空旧数据
    db.query(UserCourse).filter(UserCourse.user_id == user_id).delete()
    db.query(Goal).filter(Goal.user_id == user_id).delete()
    db.query(TeamRecruit).filter(TeamRecruit.user_id == user_id).delete()

    # 课程
    for name, credits, score, semester in courses:
        gpa_points, grade = score_to_gpa(score)
        db.add(UserCourse(
            user_id=user_id, course_name=name, credits=credits,
            score=score, grade_level=grade, gpa_points=gpa_points,
            semester=semester,
        ))

    # 依据课程计算真实 GPA 与总学分，保证看板自洽
    gpa_data = calculate_gpa([{"score": s, "credits": c} for _, c, s, _ in courses])

    # Profile
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    if not profile:
        profile = Profile(user_id=user_id)
        db.add(profile)
    profile.gpa = gpa_data["gpa"]
    profile.total_credits = gpa_data["total_credits"]
    for k, v in profile_updates.items():
        setattr(profile, k, v)

    # 目标
    for g in goals:
        db.add(Goal(user_id=user_id, is_active=True, **g))

    # 组队招募
    if recruits:
        for r in recruits:
            db.add(TeamRecruit(user_id=user_id, status="open", **r))

    return gpa_data


# ============ 账号一：软件工程（保研） ============
u1_courses = [
    ("高等数学A", 5, 93, "第1学期"),
    ("大学英语Ⅰ", 4, 83, "第1学期"),
    ("程序设计基础(C语言)", 4, 91, "第1学期"),
    ("计算机导论", 2, 96, "第1学期"),
    ("思想道德与法治", 2, 80, "第1学期"),
    ("大学体育Ⅰ", 1, 90, "第1学期"),
    ("线性代数", 4, 85, "第2学期"),
    ("数据结构", 4, 89, "第2学期"),
    ("离散数学", 3, 83, "第2学期"),
    ("大学物理", 4, 76, "第2学期"),
    ("大学英语Ⅱ", 4, 90, "第2学期"),
    ("面向对象程序设计", 3.5, 92, "第2学期"),
    ("数据库原理", 3.5, 92, "第3学期"),
    ("计算机网络", 3.5, 84, "第3学期"),
    ("概率论与数理统计", 3, 76, "第3学期"),
    ("操作系统", 3.5, 81, "第3学期"),
    ("算法设计与分析", 3, 80, "第3学期"),
    ("软件工程概论", 2, 82, "第3学期"),
]

u1_profile = {
    "required_credits": 160,
    "post_grad_plan": "保研",
    "target_school": "安徽大学",
    "target_major": "计算机科学与技术",
    "interest_area": "人工智能,软件开发",
    "skills": "Python,Java,机器学习,数据分析",
    "bio": "软件工程专业大二学生，对人工智能与软件开发有浓厚兴趣，正在备战数学建模与挑战杯竞赛，目标保研。",
}

u1_goals = [
    {"type": "保研", "description": "保送计算机科学与技术专业研究生",
     "target_gpa": 3.7, "target_school": "安徽大学", "priority": 5},
    {"type": "竞赛", "description": "获得省级及以上学科竞赛奖项",
     "target_competitions": "数学建模,挑战杯", "priority": 4},
]

u1_recruits = [
    {"title": "挑战杯创业计划赛 招募队友", "competition_name": "全国大学生挑战杯",
     "category": "创业", "description": "已有技术方案，寻找擅长文案和PPT制作的同学一起参赛。",
     "need_count": 2, "skills": "PPT,商业计划书,文案", "contact": "微信 zhangming"},
    {"title": "互联网+ 创新项目招募", "competition_name": '中国国际"互联网+"大学生创新创业大赛',
     "category": "创业", "description": "已有AI方向产品原型，招募前端和运营同学。",
     "need_count": 3, "skills": "前端,产品,运营", "contact": "微信 zhangming"},
]

# ============ 账号二：计算机（考研） ============
u2_courses = [
    ("高等数学A", 5, 88, "第1学期"),
    ("大学英语Ⅰ", 4, 85, "第1学期"),
    ("C语言程序设计", 4, 92, "第1学期"),
    ("计算机导论", 2, 90, "第1学期"),
    ("思想道德与法治", 2, 82, "第1学期"),
    ("大学体育Ⅰ", 1, 88, "第1学期"),
    ("线性代数", 4, 80, "第2学期"),
    ("数据结构", 4, 86, "第2学期"),
    ("离散数学", 3, 78, "第2学期"),
    ("大学物理", 4, 72, "第2学期"),
    ("大学英语Ⅱ", 4, 84, "第2学期"),
    ("面向对象程序设计(Java)", 3.5, 88, "第2学期"),
    ("数据库系统概论", 3.5, 90, "第3学期"),
    ("计算机组成原理", 3.5, 83, "第3学期"),
    ("概率论与数理统计", 3, 74, "第3学期"),
    ("操作系统", 3.5, 79, "第3学期"),
    ("汇编语言", 2.5, 81, "第3学期"),
    ("Web前端开发", 2, 89, "第3学期"),
]

u2_profile = {
    "required_credits": 160,
    "post_grad_plan": "考研",
    "target_school": "合肥工业大学",
    "target_major": "计算机技术",
    "interest_area": "数据分析,软件开发",
    "skills": "C++,Java,数据结构,MySQL",
    "bio": "计算机专业大二学生，计划考研，主攻数据方向，正在系统复习数学与专业课。",
}

u2_goals = [
    {"type": "考研", "description": "考上目标院校计算机专业研究生",
     "target_gpa": 3.5, "target_school": "合肥工业大学", "priority": 5},
    {"type": "竞赛", "description": "参加蓝桥杯/程序设计竞赛，提升算法能力",
     "target_competitions": "蓝桥杯,CCPC", "priority": 3},
]

u2_recruits = [
    {"title": "数学建模国赛 三人组队", "competition_name": "全国大学生数学建模竞赛",
     "category": "学科", "description": "缺一名擅长编程建模的同学，目标省一等奖以上。",
     "need_count": 1, "skills": "Python,MATLAB,建模", "contact": "QQ 112233"},
    {"title": "蓝桥杯组队刷题", "competition_name": "蓝桥杯",
     "category": "科技", "description": "组队刷题备赛蓝桥杯，希望找2名队友互相监督。",
     "need_count": 2, "skills": "算法,Java", "contact": "微信 lihua"},
]


def main():
    users = db.query(User).all()
    if not users:
        print("⚠ 没有找到账号，请先注册一个账号再运行本脚本。")
        return

    # 账号一
    u1 = db.query(User).filter(User.student_id == "123456").first()
    if u1:
        g1 = seed_user(u1.id, u1_courses, u1_profile, u1_goals, u1_recruits)
        u1.nickname = "张明"
        u1.school = "安徽信息工程学院"
        u1.class_name = "软件工程2201班"
        print(f"✓ 账号1({u1.student_id}) 张明 软件工程：GPA={g1['gpa']} 学分={g1['total_credits']} 课程={len(u1_courses)}")

    # 账号二
    u2 = db.query(User).filter(User.student_id == "11").first()
    if u2:
        g2 = seed_user(u2.id, u2_courses, u2_profile, u2_goals, u2_recruits)
        u2.nickname = "李华"
        u2.school = "安徽信息工程学院"
        u2.class_name = "计算机2202班"
        print(f"✓ 账号2({u2.student_id}) 李华 计算机：GPA={g2['gpa']} 学分={g2['total_credits']} 课程={len(u2_courses)}")

    db.commit()
    print("\n演示数据填充完成，可刷新页面查看。")
    db.close()


if __name__ == "__main__":
    main()

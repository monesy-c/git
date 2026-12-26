"""
数据库模型定义

说明：
- 使用SQLAlchemy 2.0语法
- 所有模型对应阶段2数据库设计文档中的表结构
- 默认使用SQLite，切换MySQL只需修改DATABASE_URL
"""

from sqlalchemy import (
    Column, Integer, String, Float, Text, Boolean,
    DateTime, ForeignKey, CheckConstraint, func
)
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy.ext.declarative import declared_attr
import datetime


class Base(DeclarativeBase):
    """所有模型的基类"""
    pass


class User(Base):
    """用户表 - 对应users表"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(String(20), unique=True, nullable=False, index=True, comment="学号")
    password = Column(String(255), nullable=False, comment="密码(加密)")
    nickname = Column(String(50), nullable=False, comment="昵称")
    school = Column(String(100), nullable=False, comment="学校")
    major = Column(String(100), nullable=False, comment="专业")
    grade = Column(Integer, nullable=False, comment="年级1-4")
    class_name = Column(String(50), comment="班级")
    created_at = Column(DateTime, default=datetime.datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.datetime.now, onupdate=datetime.datetime.now, comment="更新时间")

    # 关系
    profile = relationship("Profile", back_populates="user", uselist=False)
    courses = relationship("UserCourse", back_populates="user")
    goals = relationship("Goal", back_populates="user")
    plans = relationship("Plan", back_populates="user")
    reports = relationship("Report", back_populates="user")
    qa_history = relationship("QAHistory", back_populates="user")
    team_recruits = relationship("TeamRecruit", back_populates="user")


class Profile(Base):
    """用户扩展信息表 - 对应profiles表"""
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="关联用户")
    gpa = Column(Float, comment="当前GPA")
    total_credits = Column(Float, comment="已修学分")
    required_credits = Column(Float, default=160, comment="毕业要求学分")
    post_grad_plan = Column(String(50), comment="毕业去向")
    target_school = Column(String(100), comment="目标院校")
    target_major = Column(String(100), comment="目标专业")
    interest_area = Column(String(200), comment="兴趣方向")
    skills = Column(String(200), comment="技能标签")
    bio = Column(Text, comment="个人简介")

    # 关系
    user = relationship("User", back_populates="profile")


class Course(Base):
    """课程库表 - 对应courses表"""
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(20), unique=True, nullable=False, comment="课程代码")
    name = Column(String(100), nullable=False, comment="课程名称")
    credits = Column(Float, nullable=False, comment="学分")
    category = Column(String(20), comment="课程类别")
    semester = Column(Integer, comment="开课学期")
    school = Column(String(100), comment="所属学校")
    major = Column(String(100), comment="适用专业")
    description = Column(Text, comment="课程描述")

    # 关系
    user_courses = relationship("UserCourse", back_populates="course")


class UserCourse(Base):
    """用户课程成绩表 - 对应user_courses表"""
    __tablename__ = "user_courses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="关联用户")
    course_id = Column(Integer, ForeignKey("courses.id"), comment="关联课程")
    course_name = Column(String(100), comment="课程名称(冗余，方便查询)")
    credits = Column(Float, comment="学分(冗余)")
    score = Column(Float, nullable=False, comment="成绩百分制")
    grade_level = Column(String(5), comment="等级")
    gpa_points = Column(Float, comment="绩点0-4")
    semester = Column(String(20), comment="修读学期(如:第1学期)")
    taken_at = Column(DateTime, default=datetime.datetime.now, comment="修读时间")

    # 关系
    user = relationship("User", back_populates="courses")
    course = relationship("Course", back_populates="user_courses")


class Goal(Base):
    """目标表 - 对应goals表"""
    __tablename__ = "goals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="关联用户")
    type = Column(String(20), nullable=False, comment="目标类型")
    description = Column(Text, comment="目标描述")
    target_gpa = Column(Float, comment="目标GPA")
    target_competitions = Column(String(200), comment="目标竞赛")
    target_school = Column(String(100), comment="目标院校")
    priority = Column(Integer, default=3, comment="优先级1-5")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime, default=datetime.datetime.now, comment="创建时间")

    # 关系
    user = relationship("User", back_populates="goals")


class Competition(Base):
    """竞赛库表 - 对应competitions表"""
    __tablename__ = "competitions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False, comment="竞赛名称")
    organizer = Column(String(100), comment="主办单位")
    level = Column(String(20), comment="级别")
    difficulty = Column(Integer, default=3, comment="难度1-5")
    value_score = Column(Integer, default=3, comment="含金量1-5")
    category = Column(String(20), comment="类别")
    related_majors = Column(String(200), comment="相关专业")
    min_grade = Column(Integer, comment="最低年级")
    max_grade = Column(Integer, comment="最高年级")
    team_size = Column(String(50), comment="组队要求")
    register_time = Column(String(100), comment="报名时间")
    competition_time = Column(String(100), comment="比赛时间")
    description = Column(Text, comment="详细介绍")
    preparation_tips = Column(Text, comment="备赛建议")
    award_rate = Column(Integer, comment="获奖率%")
    participants = Column(Integer, comment="参赛人数")


class Plan(Base):
    """学业规划表 - 对应plans表"""
    __tablename__ = "plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="关联用户")
    title = Column(String(200), nullable=False, comment="规划标题")
    content = Column(Text, comment="规划内容JSON")
    semester = Column(String(20), comment="适用学期")
    target_gpa = Column(Float, comment="目标GPA")
    risk_warnings = Column(Text, comment="风险提醒")
    created_at = Column(DateTime, default=datetime.datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.datetime.now, onupdate=datetime.datetime.now, comment="更新时间")

    # 关系
    user = relationship("User", back_populates="plans")
    competitions = relationship("PlanCompetition", back_populates="plan")


class PlanCompetition(Base):
    """规划竞赛关联表 - 对应plan_competitions表"""
    __tablename__ = "plan_competitions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plan_id = Column(Integer, ForeignKey("plans.id"), nullable=False, comment="关联规划")
    competition_id = Column(Integer, ForeignKey("competitions.id"), nullable=False, comment="关联竞赛")
    match_score = Column(Float, comment="匹配度0-1")
    reason = Column(Text, comment="推荐理由")

    # 关系
    plan = relationship("Plan", back_populates="competitions")


class Report(Base):
    """学业报告表 - 对应reports表"""
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="关联用户")
    plan_id = Column(Integer, ForeignKey("plans.id"), comment="关联规划")
    title = Column(String(200), comment="报告标题")
    content = Column(Text, comment="报告内容HTML")
    format = Column(String(10), default="html", comment="格式")
    created_at = Column(DateTime, default=datetime.datetime.now, comment="创建时间")

    # 关系
    user = relationship("User", back_populates="reports")


class QAHistory(Base):
    """问答历史表 - 对应qa_history表"""
    __tablename__ = "qa_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="关联用户")
    question = Column(Text, nullable=False, comment="用户问题")
    answer = Column(Text, nullable=False, comment="AI回答")
    sources = Column(Text, comment="引用来源JSON")
    created_at = Column(DateTime, default=datetime.datetime.now, comment="创建时间")

    # 关系
    user = relationship("User", back_populates="qa_history")


class KnowledgeBase(Base):
    """知识库表 - 对应knowledge_base表"""
    __tablename__ = "knowledge_base"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category = Column(String(50), nullable=False, comment="类别")
    title = Column(String(200), nullable=False, comment="标题")
    content = Column(Text, nullable=False, comment="内容")
    source = Column(String(200), comment="来源")
    tags = Column(String(200), comment="标签")
    created_at = Column(DateTime, default=datetime.datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.datetime.now, onupdate=datetime.datetime.now, comment="更新时间")


class TeamRecruit(Base):
    """组队招募表 - 对应team_recruits表"""
    __tablename__ = "team_recruits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="发布者")
    title = Column(String(200), nullable=False, comment="招募标题")
    competition_name = Column(String(200), comment="目标竞赛")
    category = Column(String(50), comment="方向类别")
    description = Column(Text, comment="招募描述")
    need_count = Column(Integer, default=1, comment="需要人数")
    skills = Column(String(200), comment="技能要求")
    contact = Column(String(100), comment="联系方式")
    status = Column(String(10), default="open", comment="状态:open/closed")
    created_at = Column(DateTime, default=datetime.datetime.now, comment="发布时间")

    # 关系
    user = relationship("User", back_populates="team_recruits")

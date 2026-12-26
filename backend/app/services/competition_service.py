"""
竞赛推荐服务

说明：
- 基于用户专业、年级、兴趣推荐适合的竞赛
- 使用简单的匹配算法（可扩展为更复杂的推荐算法）
"""

import json
from typing import Optional
from app.models.models import Competition
from sqlalchemy.orm import Session


class CompetitionService:
    """竞赛推荐服务"""

    # 专业与竞赛类别映射（用于推荐匹配）
    MAJOR_CATEGORY_MAP = {
        "计算机": ["科技", "学科"],
        "软件": ["科技", "学科"],
        "信息": ["科技", "学科"],
        "电子": ["科技", "学科"],
        "电气": ["科技", "学科"],
        "自动化": ["科技", "学科"],
        "机械": ["科技", "学科"],
        "材料": ["科技", "学科"],
        "化工": ["科技", "学科"],
        "数学": ["学科", "科技"],
        "物理": ["学科", "科技"],
        "化学": ["学科", "科技"],
        "生物": ["学科", "科技"],
        "经济": ["创业", "学科"],
        "金融": ["创业", "学科"],
        "管理": ["创业", "学科"],
        "会计": ["创业", "学科"],
        "营销": ["创业", "学科"],
        "法学": ["学科", "创业"],
        "外语": ["学科"],
        "设计": ["科技", "创业"],
        "艺术": ["科技", "创业"],
    }

    def recommend_competitions(
        self,
        db: Session,
        major: str,
        grade: int,
        interest: str = "",
        limit: int = 5
    ) -> list[dict]:
        """
        推荐适合的竞赛
        Args:
            db: 数据库会话
            major: 专业
            grade: 年级
            interest: 兴趣方向
            limit: 返回数量
        Returns:
            竞赛列表，按匹配度排序
        """
        # 查询所有竞赛
        all_competitions = db.query(Competition).all()

        if not all_competitions:
            return self._get_default_competitions()

        # 获取专业对应的竞赛类别
        preferred_categories = self._get_categories_for_major(major)

        # 计算每个竞赛的匹配度
        scored = []
        for comp in all_competitions:
            score = 0.0

            # 1. 类别匹配（权重最高）
            if comp.category in preferred_categories:
                score += 0.4

            # 2. 年级匹配
            if comp.min_grade and grade >= comp.min_grade:
                score += 0.2
            if comp.max_grade and grade <= comp.max_grade:
                score += 0.2

            # 3. 专业匹配
            if major and comp.related_majors and major in comp.related_majors:
                score += 0.1

            # 4. 兴趣匹配
            if interest and interest in comp.description:
                score += 0.1

            # 5. 含金量加分
            if comp.value_score and comp.value_score >= 4:
                score += 0.05

            scored.append({
                "competition": comp,
                "match_score": round(score, 2)
            })

        # 按匹配度排序
        scored.sort(key=lambda x: x["match_score"], reverse=True)

        # 返回前limit个
        result = []
        for item in scored[:limit]:
            comp = item["competition"]
            result.append({
                "id": comp.id,
                "name": comp.name,
                "organizer": comp.organizer,
                "level": comp.level,
                "difficulty": comp.difficulty,
                "value_score": comp.value_score,
                "category": comp.category,
                "related_majors": comp.related_majors,
                "team_size": comp.team_size,
                "register_time": comp.register_time,
                "competition_time": comp.competition_time,
                "description": comp.description,
                "preparation_tips": comp.preparation_tips,
                "award_rate": comp.award_rate,
                "match_score": item["match_score"]
            })

        return result

    def _get_categories_for_major(self, major: str) -> list[str]:
        """获取专业对应的竞赛类别"""
        for key, categories in self.MAJOR_CATEGORY_MAP.items():
            if key in major:
                return categories
        return ["学科", "科技", "创业"]

    def _get_default_competitions(self) -> list[dict]:
        """返回默认竞赛列表（当数据库没有数据时）"""
        defaults = [
            {
                "id": 1,
                "name": "全国大学生数学建模竞赛",
                "organizer": "中国工业与应用数学学会",
                "level": "国家级",
                "difficulty": 4,
                "value_score": 5,
                "category": "学科",
                "related_majors": "数学,统计,计算机,金融,工程",
                "team_size": "3人组队",
                "register_time": "每年9月",
                "competition_time": "每年9月（72小时）",
                "description": "全国大学生数学建模竞赛是全国高校规模最大的基础性学科竞赛，"
                              "要求参赛者运用数学方法和计算机技术解决实际问题。",
                "preparation_tips": "建议提前学习数学建模方法，练习往年真题，"
                                   "掌握MATLAB/Python等工具。组队时注意分工：建模、编程、写作。",
                "award_rate": 25,
                "match_score": 0.8
            },
            {
                "id": 2,
                "name": "全国大学生挑战杯",
                "organizer": "共青团中央",
                "level": "国家级",
                "difficulty": 5,
                "value_score": 5,
                "category": "创业",
                "related_majors": "所有专业",
                "team_size": "3-5人",
                "register_time": "每年3月、11月",
                "competition_time": "每年6月、12月",
                "description": "挑战杯是全国性大学生课外学术科技作品竞赛，"
                              "分为“大挑”（学术作品）和“小挑”（创业计划）。",
                "preparation_tips": "大挑需要有学术成果或调研报告；小挑需要有创业项目。"
                                   "建议提前半年开始准备，找有相关经验的老师指导。",
                "award_rate": 15,
                "match_score": 0.7
            },
            {
                "id": 3,
                "name": '中国国际"互联网+"大学生创新创业大赛',
                "organizer": "教育部",
                "level": "国家级",
                "difficulty": 5,
                "value_score": 5,
                "category": "创业",
                "related_majors": "所有专业",
                "team_size": "3-15人",
                "register_time": "每年4-6月",
                "competition_time": "每年6-10月",
                "description": '中国"互联网+"大学生创新创业大赛是国内影响力最大的创新创业赛事。',
                "preparation_tips": "需要有明确的商业模式和可行的产品原型。"
                                   "建议从真实需求出发，避免“为比赛而比赛”。",
                "award_rate": 10,
                "match_score": 0.65
            },
            {
                "id": 4,
                "name": "全国大学生电子设计竞赛",
                "organizer": "教育部",
                "level": "国家级",
                "difficulty": 4,
                "value_score": 4,
                "category": "科技",
                "related_majors": "电子,电气,自动化,通信,计算机",
                "team_size": "3人组队",
                "register_time": "每年5月",
                "competition_time": "每年8-9月（4天3夜）",
                "description": "全国大学生电子设计竞赛是面向电子类专业的科技竞赛，"
                              "要求在规定时间内完成电路设计与制作。",
                "preparation_tips": "需要扎实的电路基础和动手能力。"
                                   "建议提前学习单片机、嵌入式系统，多做历年真题。",
                "award_rate": 20,
                "match_score": 0.6
            },
            {
                "id": 5,
                "name": "全国大学生程序设计竞赛（CCPC/ICPC）",
                "organizer": "中国计算机学会",
                "level": "国家级",
                "difficulty": 4,
                "value_score": 5,
                "category": "学科",
                "related_majors": "计算机,软件,信息,数学",
                "team_size": "3人组队",
                "register_time": "每年6-9月",
                "competition_time": "每年10-11月",
                "description": "中国高校计算机大赛-团体程序设计天梯赛（CCPC）"
                              "和ICPC国际大学生程序设计竞赛是算法类顶级赛事。",
                "preparation_tips": "需要扎实的算法基础。建议刷LeetCode、Codeforces，"
                                   "团队配合也很重要。",
                "award_rate": 30,
                "match_score": 0.55
            }
        ]
        return defaults


# 全局服务实例
competition_service = CompetitionService()

"""
学业规划与竞赛推荐服务

说明：
- 基于用户个人信息和知识库检索结果，生成个性化的学业规划和竞赛推荐
- 规则算法：匹配专业、年级、目标等条件，计算匹配度
"""

import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class PlanningService:
    """学业规划与竞赛推荐服务"""

    # 专业与竞赛类别的推荐映射
    MAJOR_COMPETITION_MAP = {
        "计算机": ["算法与编程", "创新创业"],
        "计算机科学与技术": ["算法与编程", "创新创业"],
        "软件": ["算法与编程"],
        "软件工程": ["算法与编程"],
        "人工智能": ["算法与编程", "学术科技"],
        "数据": ["算法与编程", "数学应用"],
        "数据科学": ["算法与编程", "数学应用"],
        "电子信息": ["电子设计"],
        "电子工程": ["电子设计"],
        "通信": ["电子设计"],
        "自动化": ["电子设计"],
        "机械": ["创新创业"],
        "材料": ["学术科技"],
        "数学": ["数学应用", "算法与编程"],
        "统计": ["数学应用"],
        "金融": ["数学应用", "创新创业"],
        "经济": ["数学应用", "创新创业"],
        "管理": ["创新创业"],
        "工商": ["创新创业"],
        "法学": ["学术科技", "创新创业"],
        "外语": [],
    }

    # 竞赛信息库（静态数据，可扩展为数据库查询）
    COMPETITION_DB = [
        {
            "id": 1,
            "name": "全国大学生程序设计竞赛（CCPC）",
            "category": "算法与编程",
            "level": "国家级",
            "difficulty": 4,
            "value": 5,
            "team_size": "3人",
            "register_time": "每年3-4月",
            "competition_time": "每年5月",
            "description": "面向全国高校学生的算法程序设计竞赛，"
                          "重点考察数据结构与算法设计能力，是计算机专业含金量最高的竞赛之一。",
            "preparation": "建议提前3个月刷题，重点掌握动态规划、图论、字符串等算法。可使用LeetCode、Codeforces练习。",
        },
        {
            "id": 2,
            "name": "中国高校计算机大赛（团体程序设计天梯赛）",
            "category": "算法与编程",
            "level": "国家级",
            "difficulty": 3,
            "value": 4,
            "team_size": "10人",
            "register_time": "每年1-2月",
            "competition_time": "每年4月",
            "description": "以团队形式参赛的编程竞赛，侧重基础算法和数据结构的掌握。",
            "preparation": "建议组队练习，每周至少完成2套模拟题，重点练习基础算法。",
        },
        {
            "id": 3,
            "name": "全国大学生数学建模竞赛",
            "category": "数学应用",
            "level": "国家级",
            "difficulty": 4,
            "value": 5,
            "team_size": "3人",
            "register_time": "每年5-6月",
            "competition_time": "每年9月（72小时）",
            "description": "三人组队在72小时内完成实际问题的数学建模与求解，要求提交论文。"
                          "适合数学、统计、计算机、工程等专业学生。",
            "preparation": "建议学习MATLAB或Python建模，掌握优化、统计、预测等常用模型，提前练习历年真题。",
        },
        {
            "id": 4,
            "name": "全国大学生电子设计竞赛",
            "category": "电子设计",
            "level": "国家级",
            "difficulty": 4,
            "value": 4,
            "team_size": "3人",
            "register_time": "每年5月",
            "competition_time": "每年8月（4天3夜）",
            "description": "四天三夜完成电子系统设计与制作，"
                          "考察电路设计、嵌入式开发、调试能力。适合电子、通信、自动化等专业。",
            "preparation": "需扎实的模电、数电基础，建议提前练习单片机、FPGA等嵌入式开发。",
        },
        {
            "id": 5,
            "name": "\"互联网+\"大学生创新创业大赛",
            "category": "创新创业",
            "level": "国家级",
            "difficulty": 5,
            "value": 5,
            "team_size": "3-15人",
            "register_time": "每年4-6月",
            "competition_time": "每年6-10月",
            "description": "国内影响力最大的创新创业赛事，"
                          "需要有明确的商业模式和可行的产品原型。适合所有专业学生参加。",
            "preparation": "需有明确的市场需求分析，建议从真实痛点出发，准备商业计划书和产品Demo。",
        },
        {
            "id": 6,
            "name": "\"挑战杯\"全国大学生课外学术科技作品竞赛",
            "category": "学术科技",
            "level": "国家级",
            "difficulty": 5,
            "value": 5,
            "team_size": "3-5人",
            "register_time": "每年3月、11月",
            "competition_time": "每年6月、12月",
            "description": "分为\"大挑\"（学术作品）和\"小挑\"（创业计划），"
                          "要求有学术成果或调研报告。适合所有专业学生。",
            "preparation": "大挑需要发表论文或完成科研课题；小挑需要完整的商业计划书和项目演示。",
        },
        {
            "id": 7,
            "name": "全国大学生信息安全竞赛（CISCN）",
            "category": "算法与编程",
            "level": "国家级",
            "difficulty": 4,
            "value": 5,
            "team_size": "3人",
            "register_time": "每年4-5月",
            "competition_time": "每年7月",
            "description": "网络安全方向的专业竞赛，考察攻防技术和安全知识。"
                          "适合计算机、信息安全等专业学生。",
            "preparation": "需掌握Web安全、逆向工程、密码学等知识，建议参加CTF比赛积累经验。",
        },
        {
            "id": 8,
            "name": "全国大学生英语竞赛（NECCS）",
            "category": "综合能力",
            "level": "国家级",
            "difficulty": 2,
            "value": 3,
            "team_size": "个人",
            "register_time": "每年12月-次年1月",
            "competition_time": "每年4-5月",
            "description": "面向全国大学生的英语综合能力竞赛，"
                          "分为A、B、C、D四类，适合不同专业的学生参加。",
            "preparation": "重点练习阅读理解、写作和翻译，关注历年真题的题型和难度。",
        },
    ]

    # 年级可参加的竞赛范围
    GRADE_COMPATIBILITY = {
        1: [1, 2, 3, 5, 6, 8],   # 大一：广泛参加，侧重基础
        2: [1, 2, 3, 4, 5, 6, 7, 8],  # 大二：核心竞赛主力期
        3: [1, 2, 3, 4, 5, 6, 7, 8],  # 大三：深度参与期
        4: [5, 6],   # 大四：侧重创业类和成果展示
    }

    # 学业路线模板（按专业分类）
    ACADEMIC_ROADMAPS = {
        "计算机": {
            "focus_courses": ["数据结构", "操作系统", "计算机网络",
                            "数据库系统", "算法设计与分析", "机器学习"],
            "skill_directions": ["算法与数据结构", "系统开发", "人工智能",
                                "数据分析", "网络安全", "全栈开发"],
            "advice": "计算机专业重在实践，建议大二开始参与开源项目或实验室课题，"
                     "大三确定一个技术方向深入，同时积极参加算法类竞赛。"
        },
        "电子信息": {
            "focus_courses": ["电路基础", "数字电子技术", "信号与系统",
                            "微机原理", "通信原理", "嵌入式系统"],
            "skill_directions": ["硬件设计", "嵌入式开发", "通信技术",
                                "信号处理", "集成电路设计"],
            "advice": "电子信息专业注重动手能力，建议大二开始进入实验室，"
                     "大三参加电子设计竞赛，积累实际项目经验。"
        },
        "数学": {
            "focus_courses": ["数学分析", "高等代数", "概率论与数理统计",
                            "实变函数", "运筹学", "数值分析"],
            "skill_directions": ["数学建模", "统计分析", "量化金融",
                                "算法研究", "教育培训"],
            "advice": "数学专业基础扎实，建议参加数学建模竞赛，"
                     "同时学习Python或MATLAB等工具，将数学能力应用到实际问题中。"
        },
    }

    def recommend_competitions(self, user_info: Dict) -> List[Dict]:
        """
        根据用户信息推荐竞赛

        Args:
            user_info: 用户信息字典，包含major、grade、goal等字段

        Returns:
            推荐竞赛列表，按匹配度排序，每个包含竞赛信息和匹配理由
        """
        major = user_info.get("major", "")
        grade = user_info.get("grade", 2)
        goal = user_info.get("goal", "")

        # 获取专业对应的竞赛类别偏好
        preferred_categories = self._get_major_categories(major)

        # 获取年级允许参加的竞赛
        allowed_ids = self.GRADE_COMPATIBILITY.get(grade, [])

        scored = []
        for comp in self.COMPETITION_DB:
            if comp["id"] not in allowed_ids:
                continue

            score = 0
            reasons = []

            # 1. 专业匹配（权重最高）
            if comp["category"] in preferred_categories:
                score += 40
                reasons.append(f"与{major}专业高度相关")

            # 2. 目标匹配
            if goal:
                if "考研" in goal or "保研" in goal:
                    if comp["value"] >= 4:
                        score += 20
                        reasons.append("高含金量竞赛，有利于保研/考研")
                if "就业" in goal:
                    if comp["category"] in ["创新创业", "算法与编程"]:
                        score += 15
                        reasons.append("实践性强，有利于求职")

            # 3. 难度适配
            if grade >= 3 and comp["difficulty"] >= 4:
                score += 10
                reasons.append("适合有经验的同学挑战")
            elif grade <= 1 and comp["difficulty"] <= 3:
                score += 10
                reasons.append("难度适中，适合低年级入门")

            if score > 0:
                scored.append({
                    **comp,
                    "match_score": score,
                    "match_reason": "；".join(reasons[:2])
                })

        # 按匹配度排序
        scored.sort(key=lambda x: x["match_score"], reverse=True)

        return scored[:5]

    def generate_academic_plan(self, user_info: Dict) -> Dict:
        """
        生成学业规划路线

        Args:
            user_info: 用户信息

        Returns:
            学业规划字典
        """
        major = user_info.get("major", "")
        grade = user_info.get("grade", 1)
        goal = user_info.get("goal", "")

        # 获取专业路线模板
        roadmap = self._get_roadmap_for_major(major)

        # 根据年级确定当前阶段建议
        stage_advice = self._get_stage_advice(grade)

        # 根据目标调整建议
        goal_advice = self._get_goal_advice(goal)

        return {
            "major": major,
            "grade": grade,
            "current_stage": stage_advice,
            "focus_courses": roadmap["focus_courses"],
            "skill_directions": roadmap["skill_directions"],
            "major_advice": roadmap["advice"],
            "goal_advice": goal_advice,
            "next_steps": self._get_next_steps(grade, goal)
        }

    def _get_major_categories(self, major: str) -> List[str]:
        """获取专业对应的竞赛类别偏好"""
        for key, categories in self.MAJOR_COMPETITION_MAP.items():
            if key in major:
                return categories
        return ["创新创业", "学术科技"]

    def _get_roadmap_for_major(self, major: str) -> Dict:
        """获取专业的学业路线模板"""
        for key, roadmap in self.ACADEMIC_ROADMAPS.items():
            if key in major:
                return roadmap
        # 返回通用模板
        return {
            "focus_courses": ["专业核心课程", "专业选修课", "实践课程"],
            "skill_directions": ["专业技能", "通用能力", "跨学科能力"],
            "advice": "建议结合专业培养方案，重点关注核心课程，"
                     "同时积极参与实践项目和学科竞赛。"
        }

    def _get_stage_advice(self, grade: int) -> str:
        """根据年级给出阶段性建议"""
        advice = {
            1: "大一阶段：打牢基础课程，了解专业方向，积极参加校园活动和社团，探索兴趣。",
            2: "大二阶段：深入学习专业核心课程，确定1-2个竞赛方向，开始系统性备赛。",
            3: "大三阶段：专业方向深耕，参加高含金量竞赛，积累项目经验，准备保研或考研。",
            4: "大四阶段：完成毕业设计，冲刺保研/考研/就业，将所学应用于实际。"
        }
        return advice.get(grade, advice[2])

    def _get_goal_advice(self, goal: str) -> str:
        """根据目标给出建议"""
        if not goal:
            return "暂未设定明确目标，建议先探索兴趣方向，再确定目标。"

        advice = {
            "保研": "保研看重绩点排名和综合表现。建议保持高绩点（3.5+），"
                   "参加1-2项高含金量竞赛，争取发表论文或科研项目经历。"
        }
        for key in advice:
            if key in goal:
                return advice[key]

        if "考研" in goal:
            return (
                "考研需要系统准备。建议大三开始复习，重点关注数学、英语和专业课，"
                "了解目标院校的报录比和考试科目。"
            )

        if "就业" in goal:
            return (
                "就业看重实践能力和项目经验。建议多参加实践项目和竞赛，"
                "提前准备简历和面试，关注校招信息。"
            )

        if "留学" in goal:
            return (
                "留学需要提前规划语言考试和文书准备。建议大二开始准备托福/雅思，"
                "保持良好的绩点，积累科研或实习经历。"
            )

        return "建议结合个人情况，明确具体目标后再制定详细计划。"

    def _get_next_steps(self, grade: int, goal: str) -> List[str]:
        """获取下一步行动建议"""
        steps = []

        if grade <= 1:
            steps.append("了解专业培养方案和毕业要求")
            steps.append("参加1-2个校园活动，探索兴趣方向")
            steps.append("保持良好绩点，打牢基础课程")
        else:
            steps.append("确定1-2个竞赛方向并开始备赛")
            steps.append("参加与专业相关的实践活动或项目")
            steps.append("定期更新学业进度，调整规划")

        if goal:
            if "保研" in goal:
                steps.append("关注本校保研政策和名额")
            elif "考研" in goal:
                steps.append("开始收集目标院校考研信息")
            elif "就业" in goal:
                steps.append("准备简历和作品集")

        return steps


# 全局服务实例
planning_service = PlanningService()

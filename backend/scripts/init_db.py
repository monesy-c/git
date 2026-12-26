"""
初始化脚本：
1. 创建数据库表
2. 导入示例知识库数据
3. 导入示例竞赛数据

运行方式：
    python scripts/init_db.py
"""

import sys
import os

# 添加backend目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import init_db, SessionLocal
from app.models.models import (
    User, Profile, Course, UserCourse, Competition,
    Plan, Report, QAHistory, KnowledgeBase
)
from app.core.auth import hash_password
from app.services.rag_service import rag_service


def init_sample_data():
    """导入示例数据"""
    db = SessionLocal()

    try:
        # 1. 创建示例竞赛数据
        print("正在导入示例竞赛数据...")
        sample_competitions = [
            Competition(
                name="全国大学生数学建模竞赛",
                organizer="中国工业与应用数学学会",
                level="国家级",
                difficulty=4,
                value_score=5,
                category="学科",
                related_majors="数学,统计,计算机,金融,工程",
                min_grade=1, max_grade=4,
                team_size="3人组队",
                register_time="每年9月",
                competition_time="每年9月（72小时）",
                description="全国大学生数学建模竞赛是全国高校规模最大的基础性学科竞赛。",
                preparation_tips="建议提前学习数学建模方法，练习往年真题。",
                award_rate=25,
                participants=100000
            ),
            Competition(
                name="全国大学生挑战杯",
                organizer="共青团中央",
                level="国家级",
                difficulty=5,
                value_score=5,
                category="创业",
                related_majors="所有专业",
                min_grade=1, max_grade=4,
                team_size="3-5人",
                register_time="每年3月、11月",
                competition_time="每年6月、12月",
                description="挑战杯是全国性大学生课外学术科技作品竞赛。",
                preparation_tips="大挑需要学术成果；小挑需要创业项目。",
                award_rate=15,
                participants=200000
            ),
            Competition(
                name='中国国际"互联网+"大学生创新创业大赛',
                organizer="教育部",
                level="国家级",
                difficulty=5,
                value_score=5,
                category="创业",
                related_majors="所有专业",
                min_grade=1, max_grade=4,
                team_size="3-15人",
                register_time="每年4-6月",
                competition_time="每年6-10月",
                description='中国"互联网+"大学生创新创业大赛是国内影响力最大的创新创业赛事。',
                preparation_tips="需要有明确的商业模式和可行的产品原型。",
                award_rate=10,
                participants=500000
            ),
            Competition(
                name="全国大学生电子设计竞赛",
                organizer="教育部",
                level="国家级",
                difficulty=4,
                value_score=4,
                category="科技",
                related_majors="电子,电气,自动化,通信,计算机",
                min_grade=2, max_grade=4,
                team_size="3人组队",
                register_time="每年5月",
                competition_time="每年8-9月（4天3夜）",
                description="全国大学生电子设计竞赛是面向电子类专业的科技竞赛。",
                preparation_tips="需要扎实的电路基础和动手能力。",
                award_rate=20,
                participants=50000
            ),
            Competition(
                name="全国大学生程序设计竞赛（CCPC）",
                organizer="中国计算机学会",
                level="国家级",
                difficulty=4,
                value_score=5,
                category="学科",
                related_majors="计算机,软件,信息,数学",
                min_grade=2, max_grade=4,
                team_size="3人组队",
                register_time="每年6-9月",
                competition_time="每年10-11月",
                description="中国高校计算机大赛-团体程序设计天梯赛。",
                preparation_tips="需要扎实的算法基础，建议刷LeetCode。",
                award_rate=30,
                participants=30000
            ),
        ]
        for comp in sample_competitions:
            existing = db.query(Competition).filter(Competition.name == comp.name).first()
            if not existing:
                db.add(comp)
        db.commit()

        # 2. 创建示例知识库数据
        print("正在导入示例知识库数据...")
        sample_knowledge = [
            KnowledgeBase(
                category="FAQ",
                title="保研政策",
                content="保研一般要求绩点达到3.0以上（部分学校要求3.5+），需要关注本校保研政策。"
                       "保研评价通常包括：成绩排名（占70%-80%）、竞赛获奖、论文发表、社会实践等综合评价。"
                       "建议从大二开始关注并准备，保持成绩排名在专业前30%。",
                source="通用保研政策",
                tags="保研,推免,研究生"
            ),
            KnowledgeBase(
                category="FAQ",
                title="绩点计算方法",
                content="绩点（GPA）是衡量学习成绩的指标，国内一般采用4.0制。"
                       "计算方法：每门课绩点×学分，求和后除以总学分。"
                       "90分=4.0，85分=3.7，80分=3.0，75分=2.7，70分=2.0，60分=1.0。"
                       "挂科绩点为0，需要重修才能消除影响。",
                source="通用绩点计算规则",
                tags="绩点,GPA,成绩"
            ),
            KnowledgeBase(
                category="FAQ",
                title="竞赛选择建议",
                content="建议参加的竞赛包括：\n"
                       "1. 学科竞赛：数学建模、程序设计、电子设计等\n"
                       "2. 创新创业：挑战杯、互联网+、三创赛等\n"
                       "3. 专业技能：根据专业选择相关竞赛\n"
                       "建议从大二开始参加，选择1-2个重点突破，避免贪多。",
                source="学业规划建议",
                tags="竞赛,比赛,获奖"
            ),
            KnowledgeBase(
                category="FAQ",
                title="选课策略",
                content="选课建议：\n"
                       "1. 必修课优先，确保不挂科\n"
                       "2. 适当选择自己感兴趣或对未来发展有帮助的选修课\n"
                       "3. 注意学分分布，避免某学期过重\n"
                       "4. 关注课程评价，避免'名师杀手'课\n"
                       "5. 大一大二多尝试，大三开始聚焦方向",
                source="学业规划建议",
                tags="选课,学分,规划"
            ),
        ]
        for kb in sample_knowledge:
            existing = db.query(KnowledgeBase).filter(KnowledgeBase.title == kb.title).first()
            if not existing:
                db.add(kb)
        db.commit()

        print("✓ 示例数据导入完成")
        print(f"  - 竞赛数据: {len(sample_competitions)}条")
        print(f"  - 知识库数据: {len(sample_knowledge)}条")

        # 3. 构建向量知识库（需要LangChain）
        try:
            print("\n正在构建向量知识库...")
            rag_service.build_knowledge_base()
        except Exception as e:
            print(f"⚠ 向量库构建跳过: {e}")
            print("  这不影响基本功能，RAG问答将使用本地规则引擎")

    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 50)
    print("学途智导 - 数据库初始化")
    print("=" * 50)

    # 1. 初始化数据库表
    init_db()

    # 2. 导入示例数据
    init_sample_data()

    print("\n" + "=" * 50)
    print("初始化完成！可以启动服务了")
    print("启动命令：uvicorn app.main:app --reload --port 8000")
    print("=" * 50)

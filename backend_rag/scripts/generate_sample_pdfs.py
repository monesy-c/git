"""
生成示例PDF文件

说明：
- 创建模拟的培养方案和竞赛通知PDF，用于测试RAG功能
- 运行：python scripts/generate_sample_pdfs.py
- 需要安装reportlab：pip install reportlab
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib.colors import HexColor
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


def create_sample_pdfs(output_dir: str):
    """创建示例PDF文件"""

    if not REPORTLAB_AVAILABLE:
        print("需要安装reportlab: pip install reportlab")
        return

    os.makedirs(output_dir, exist_ok=True)

    # 注册中文字体（使用系统自带字体）
    font_paths = [
        ("SimSun", "C:/Windows/Fonts/simsun.ttc"),
        ("MSYH", "C:/Windows/Fonts/msyh.ttc"),
    ]
    registered = False
    for name, path in font_paths:
        if os.path.exists(path):
            try:
                pdfmetrics.registerFont(TTFont(name, path))
                FONT_NAME = name
                registered = True
                break
            except Exception:
                continue

    if not registered:
        FONT_NAME = "Helvetica"
        print("警告：未找到中文字体，PDF中文可能显示异常")

    # 样式
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle', parent=styles['Title'],
        fontName=FONT_NAME, fontSize=18, spaceAfter=20
    )
    h2_style = ParagraphStyle(
        'CustomH2', parent=styles['Heading2'],
        fontName=FONT_NAME, fontSize=14, spaceBefore=12, spaceAfter=8
    )
    normal_style = ParagraphStyle(
        'CustomNormal', parent=styles['Normal'],
        fontName=FONT_NAME, fontSize=10, leading=16, spaceAfter=6
    )

    # ===== 培养方案 =====
    cultivation_content = [
        Paragraph("计算机科学与技术专业培养方案（2024版）", title_style),
        Spacer(1, 10),

        Paragraph("一、培养目标", h2_style),
        Paragraph("本专业培养具有良好的科学素养，系统地掌握计算机科学与技术的"
                 "基本理论、基本知识和基本技能，能在科研、教育、企业、事业、"
                 "技术和行政管理等单位从事计算机科学研究、教学、应用开发和管理工作的高级专门人才。", normal_style),

        Paragraph("二、毕业要求", h2_style),
        Paragraph("1. 掌握计算机科学与技术的基本理论和基本知识", normal_style),
        Paragraph("2. 具有研究开发计算机软硬件系统的基本能力", normal_style),
        Paragraph("3. 了解计算机学科的发展动态和前沿技术", normal_style),
        Paragraph("4. 具备良好的工程实践能力和创新意识", normal_style),
        Paragraph("5. 掌握一门外国语，能阅读本专业外文资料", normal_style),

        Paragraph("三、学分要求", h2_style),
        Paragraph("毕业总学分：160学分", normal_style),
        Paragraph("其中：", normal_style),
        Paragraph("- 公共基础课：30学分", normal_style),
        Paragraph("- 专业基础课：50学分", normal_style),
        Paragraph("- 专业核心课：40学分", normal_style),
        Paragraph("- 专业选修课：20学分", normal_style),
        Paragraph("- 实践环节：20学分", normal_style),

        Paragraph("四、核心课程", h2_style),
        Paragraph("大二上：数据结构（4学分）、计算机组成原理（3学分）", normal_style),
        Paragraph("大二下：操作系统（3学分）、计算机网络（3学分）", normal_style),
        Paragraph("大三上：数据库系统（4学分）、软件工程（3学分）", normal_style),
        Paragraph("大三下：机器学习（3学分）、分布式系统（3学分）", normal_style),

        Paragraph("五、保研政策", h2_style),
        Paragraph("1. 绩点要求：专业排名前30%，绩点不低于3.0", normal_style),
        Paragraph("2. 综合素质：参加学科竞赛获省级以上奖励，或发表论文", normal_style),
        Paragraph("3. 外语要求：英语四级达到425分以上", normal_style),
        Paragraph("4. 推荐比例：专业总人数的15%-20%", normal_style),
    ]

    doc = SimpleDocTemplate(
        os.path.join(output_dir, "计算机专业培养方案.pdf"),
        pagesize=A4
    )
    doc.build(cultivation_content)
    print("✓ 已创建：计算机专业培养方案.pdf")

    # ===== 竞赛通知 =====
    competition_content = [
        Paragraph("关于举办2026年全国大学生程序设计竞赛的通知", title_style),
        Spacer(1, 10),

        Paragraph("各高等学校：", normal_style),
        Paragraph("经教育部批准，中国计算机学会主办2026年全国大学生程序设计竞赛"
                 "（CCPC）。现将有关事项通知如下：", normal_style),

        Paragraph("一、竞赛时间", h2_style),
        Paragraph("报名时间：2026年3月15日-4月15日", normal_style),
        Paragraph("比赛时间：2026年5月18日", normal_style),

        Paragraph("二、参赛对象", h2_style),
        Paragraph("全国各高校在校本科生、研究生均可参加", normal_style),
        Paragraph("每队3人，需同一所学校", normal_style),

        Paragraph("三、竞赛内容", h2_style),
        Paragraph("竞赛题目涵盖数据结构、算法设计、数学基础等方面", normal_style),
        Paragraph("比赛时长5小时，共8-13道题目", normal_style),
        Paragraph("选手可使用C、C++、Java、Python等编程语言", normal_style),

        Paragraph("四、奖项设置", h2_style),
        Paragraph("金奖：参赛队数的5%", normal_style),
        Paragraph("银奖：参赛队数的10%", normal_style),
        Paragraph("铜奖：参赛队数的15%", normal_style),
        Paragraph("获奖团队可获得保研加分、奖学金等政策支持", normal_style),

        Paragraph("五、报名方式", h2_style),
        Paragraph("通过CCPC官方网站在线报名", normal_style),
        Paragraph("报名费：200元/队", normal_style),
    ]

    doc = SimpleDocTemplate(
        os.path.join(output_dir, "程序设计竞赛通知.pdf"),
        pagesize=A4
    )
    doc.build(competition_content)
    print("✓ 已创建：程序设计竞赛通知.pdf")

    # ===== 保研政策文件 =====
    policy_content = [
        Paragraph("2026年推荐免试攻读研究生工作实施办法", title_style),
        Spacer(1, 10),

        Paragraph("一、推免条件", h2_style),
        Paragraph("1. 品行优良，无违法违纪记录", normal_style),
        Paragraph("2. 学习成绩优秀，专业排名在前30%以内", normal_style),
        Paragraph("3. 全国大学英语四级成绩达到425分以上", normal_style),
        Paragraph("4. 具备一定的科研能力或创新潜质", normal_style),

        Paragraph("二、综合评价体系", h2_style),
        Paragraph("推免综合成绩 = 学业成绩（70%）+ 综合素质（30%）", normal_style),
        Paragraph("其中综合素质包括：", normal_style),
        Paragraph("- 学科竞赛获奖：国家级一等奖+5分，二等奖+3分，三等奖+2分；省级+1分", normal_style),
        Paragraph("- 学术论文：SCI/EI收录+5分，核心期刊+3分", normal_style),
        Paragraph("- 专利发明：发明专利+5分，实用新型+2分", normal_style),
        Paragraph("- 社会实践：校级以上优秀+2分", normal_style),

        Paragraph("三、推免流程", h2_style),
        Paragraph("1. 9月10日前：学生提交申请材料", normal_style),
        Paragraph("2. 9月15日-20日：学院审核并公示名单", normal_style),
        Paragraph("3. 9月25日前：学校审定并上报", normal_style),
        Paragraph("4. 10月：接收院校发放接收函", normal_style),

        Paragraph("四、注意事项", h2_style),
        Paragraph("1. 推免生需在规定时间内确认接收院校", normal_style),
        Paragraph("2. 获得推免资格后不得参加全国硕士研究生统考", normal_style),
        Paragraph("3. 如弄虚作假，取消推免资格并给予处分", normal_style),
    ]

    doc = SimpleDocTemplate(
        os.path.join(output_dir, "保研政策实施办法.pdf"),
        pagesize=A4
    )
    doc.build(policy_content)
    print("✓ 已创建：保研政策实施办法.pdf")

    print(f"\n示例PDF已生成到: {output_dir}")
    print("共3个文件")


if __name__ == "__main__":
    from config import PDF_DIR
    create_sample_pdfs(PDF_DIR)

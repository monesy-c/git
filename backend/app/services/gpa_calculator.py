"""
绩点计算逻辑

说明：
- 支持标准4.0绩点制（国内高校主流）
- 百分制成绩转换为绩点的映射规则：
  90-100: 4.0 (A)
  85-89: 3.7 (A-)
  82-84: 3.3 (B+)
  78-81: 3.0 (B)
  75-77: 2.7 (B-)
  72-74: 2.3 (C+)
  68-71: 2.0 (C)
  64-67: 1.5 (C-)
  60-63: 1.0 (D)
  <60: 0 (F)
"""

def score_to_gpa(score: float) -> tuple[float, str]:
    """
    百分制成绩转换为绩点和等级
    Args:
        score: 百分制成绩（0-100）
    Returns:
        (绩点, 等级) 例如 (3.7, "A-")
    """
    if score >= 90:
        return 4.0, "A"
    elif score >= 85:
        return 3.7, "A-"
    elif score >= 82:
        return 3.3, "B+"
    elif score >= 78:
        return 3.0, "B"
    elif score >= 75:
        return 2.7, "B-"
    elif score >= 72:
        return 2.3, "C+"
    elif score >= 68:
        return 2.0, "C"
    elif score >= 64:
        return 1.5, "C-"
    elif score >= 60:
        return 1.0, "D"
    else:
        return 0.0, "F"


def calculate_gpa(courses: list[dict]) -> dict:
    """
    计算GPA
    Args:
        courses: 课程列表，每项包含 {'score': 成绩, 'credits': 学分}
    Returns:
        {
            'gpa': 加权平均绩点,
            'total_credits': 总学分,
            'total_score_weighted': 加权总分,
            'details': 每门课的绩点和等级
        }
    """
    if not courses:
        return {
            'gpa': 0.0,
            'total_credits': 0.0,
            'total_score_weighted': 0.0,
            'details': []
        }

    total_credits = 0.0
    total_gpa_weighted = 0.0
    details = []

    for course in courses:
        score = course['score']
        credits = course['credits']
        gpa_points, grade = score_to_gpa(score)

        total_credits += credits
        total_gpa_weighted += gpa_points * credits

        details.append({
            'score': score,
            'credits': credits,
            'gpa_points': gpa_points,
            'grade': grade
        })

    # 加权平均绩点
    gpa = total_gpa_weighted / total_credits if total_credits > 0 else 0.0

    return {
        'gpa': round(gpa, 2),
        'total_credits': round(total_credits, 1),
        'total_gpa_weighted': round(total_gpa_weighted, 2),
        'details': details
    }


def estimate_required_scores(current_gpa: float, current_credits: float,
                            target_gpa: float, remaining_credits: float) -> dict:
    """
    估算达到目标GPA还需要的成绩
    Args:
        current_gpa: 当前GPA
        current_credits: 已修学分
        target_gpa: 目标GPA
        remaining_credits: 剩余学分
    Returns:
        {
            'required_avg_gpa': 需要的剩余课程平均绩点,
            'required_avg_score': 对应的百分制平均分,
            'is_achievable': 是否可行,
            'gap': 差距（绩点）
        }
    """
    # 公式：(当前GPA*当前学分 + 剩余GPA*剩余学分) / (当前学分+剩余学分) = 目标GPA
    # 反推：剩余GPA = (目标GPA*(当前学分+剩余学分) - 当前GPA*当前学分) / 剩余学分
    total_credits = current_credits + remaining_credits
    required_remaining_gpa = (target_gpa * total_credits - current_gpa * current_credits) / remaining_credits

    # 判断是否可行（最高绩点4.0）
    is_achievable = required_remaining_gpa <= 4.0

    # 反推百分制平均分
    # 简化处理：使用映射关系反推
    if required_remaining_gpa >= 4.0:
        required_avg_score = 95
    elif required_remaining_gpa >= 3.7:
        required_avg_score = 87
    elif required_remaining_gpa >= 3.3:
        required_avg_score = 83
    elif required_remaining_gpa >= 3.0:
        required_avg_score = 79
    elif required_remaining_gpa >= 2.7:
        required_avg_score = 76
    elif required_remaining_gpa >= 2.3:
        required_avg_score = 73
    elif required_remaining_gpa >= 2.0:
        required_avg_score = 69
    elif required_remaining_gpa >= 1.5:
        required_avg_score = 65
    elif required_remaining_gpa >= 1.0:
        required_avg_score = 61
    else:
        required_avg_score = 60

    gap = round(target_gpa - current_gpa, 2)

    return {
        'required_avg_gpa': round(required_remaining_gpa, 2),
        'required_avg_score': required_avg_score,
        'is_achievable': is_achievable,
        'gap': gap
    }

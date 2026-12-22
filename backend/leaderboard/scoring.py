"""
刷题榜评分算法

评分维度与权重：
- 题量分：50%（每100题得5分，上限50）
- 时长分：25%（每小时得0.625分，上限25）
- 正确率分：15%（归一化到0-15）
- 覆盖率分：10%（去重题数/题库总量×10）
"""
from decimal import Decimal


def calculate_user_score(user):
    """
    计算用户的综合评分
    返回 Decimal 类型，保留2位小数
    """
    from cs_questions.models import CsQuestion
    from quiz.models import QuizRecord, QuizMistake

    # 1. 题量分（50%）
    # 使用 QuizRecord 实时统计
    total_answered = QuizRecord.objects.filter(user=user).count()

    # 每刷100题得5分，上限50分
    volume_score = min(total_answered / 100 * 5, 50)
    volume_score = Decimal(str(volume_score))

    # 2. 时长分（25%）
    # 每小时(3600秒)得0.625分，上限25分
    total_seconds = user.total_study_seconds or 0
    time_score = min(total_seconds / 3600 * 0.625, 25)
    time_score = Decimal(str(time_score))

    # 3. 正确率分（15%）
    correct_count = QuizRecord.objects.filter(user=user, is_correct=True).count()

    if total_answered > 0:
        correct_rate = correct_count / total_answered
    else:
        correct_rate = 0
    accuracy_score = Decimal(str(correct_rate * 100)) * Decimal('0.15')  # 0-15分

    # 4. 覆盖率分（10%）
    # 去重题数 / 题库总量 × 10
    bank_total = CsQuestion.objects.filter(is_published=True).count()
    if bank_total > 0:
        distinct_count = QuizRecord.objects.filter(
            user=user
        ).values('cs_question').distinct().count()
        coverage_score = Decimal(str(distinct_count / bank_total * 10))
    else:
        coverage_score = Decimal('0')

    # 5. 已掌握错题加分（额外奖励，上限5分）
    mastered_count = QuizMistake.objects.filter(
        user=user, is_mastered=True
    ).count()
    mastered_score = min(mastered_count * 0.05, 5)
    mastered_score = Decimal(str(mastered_score))

    # 综合评分
    total_score = accuracy_score + volume_score + time_score + coverage_score + mastered_score

    return round(total_score, 2)


def update_all_ranks():
    """
    更新所有上榜用户的排名
    按 total_score 降序排列
    """
    from .models import LeaderboardConfig

    # 获取所有上榜用户，按分数降序
    configs = LeaderboardConfig.objects.filter(
        is_joined=True
    ).order_by('-total_score')

    for rank, config in enumerate(configs, start=1):
        if config.rank != rank:
            config.rank = rank
            config.save(update_fields=['rank'])

    return configs.count()

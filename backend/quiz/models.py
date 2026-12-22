"""
quiz/models.py - 答题、错题本、收藏、笔记模型
表名前缀: quiz_
"""
from django.db import models
from django.conf import settings


class QuizRecord(models.Model):
    """
    quiz_records - 用户答题记录（核心业务表）
    每答一道题写一条记录
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name='quiz_records', verbose_name='用户')
    # 关联计算机题目（未来可扩展为通用外键支持多专业）
    cs_question = models.ForeignKey('cs_questions.CsQuestion', on_delete=models.CASCADE,
                                     null=True, blank=True,
                                     related_name='quiz_records', verbose_name='计算机题目')
    # 未来扩展：law_question / med_question 等

    user_answer = models.TextField(verbose_name='用户作答')
    is_correct = models.BooleanField(verbose_name='是否正确')
    time_spent = models.SmallIntegerField(default=0, verbose_name='答题用时（秒）')

    # 答题场景
    practice_mode = models.CharField(
        max_length=20,
        choices=[
            ('free', '自由练习'),
            ('chapter', '章节练习'),
            ('exam', '模拟考试'),
            ('review', '错题复习'),
        ],
        default='free', verbose_name='练习模式'
    )
    question_set = models.ForeignKey(
        'cs_questions.CsQuestionSet', on_delete=models.SET_NULL,
        null=True, blank=True, verbose_name='所属题集'
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='答题时间')

    class Meta:
        db_table = 'quiz_records'
        verbose_name = '答题记录'
        verbose_name_plural = '答题记录列表'
        indexes = [
            models.Index(fields=['user', 'cs_question']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['user', 'is_correct']),
        ]

    def __str__(self):
        result = '✓' if self.is_correct else '✗'
        return f'{self.user} {result} Q{self.cs_question_id}'


class QuizMistake(models.Model):
    """
    quiz_mistakes - 错题本
    错题本是产品粘性的核心，数据积累越多用户越不愿意走
    同一道题多次答错只保留一条记录（更新wrong_count）
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name='mistakes', verbose_name='用户')
    cs_question = models.ForeignKey('cs_questions.CsQuestion', on_delete=models.CASCADE,
                                     null=True, blank=True,
                                     related_name='in_mistakes', verbose_name='计算机题目')

    wrong_count = models.SmallIntegerField(default=1, verbose_name='答错次数')
    last_wrong_at = models.DateTimeField(auto_now=True, verbose_name='最近一次答错')
    first_wrong_at = models.DateTimeField(auto_now_add=True, verbose_name='首次答错')

    # 掌握状态
    is_mastered = models.BooleanField(default=False, verbose_name='是否已掌握')
    mastered_at = models.DateTimeField(null=True, blank=True, verbose_name='掌握时间')

    # 用户备注（可以自己写笔记）
    user_note = models.TextField(null=True, blank=True, verbose_name='用户笔记')

    class Meta:
        db_table = 'quiz_mistakes'
        verbose_name = '错题本'
        verbose_name_plural = '错题本列表'
        unique_together = [('user', 'cs_question')]
        indexes = [
            models.Index(fields=['user', 'is_mastered']),
            models.Index(fields=['user', 'last_wrong_at']),
        ]

    def __str__(self):
        return f'{self.user} 错题: Q{self.cs_question_id} (×{self.wrong_count})'


class QuizFavorite(models.Model):
    """
    quiz_favorites - 收藏夹
    用户主动收藏的题目
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name='favorites', verbose_name='用户')
    cs_question = models.ForeignKey('cs_questions.CsQuestion', on_delete=models.CASCADE,
                                     null=True, blank=True, verbose_name='计算机题目')
    user_note = models.TextField(null=True, blank=True, verbose_name='收藏备注')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='收藏时间')

    class Meta:
        db_table = 'quiz_favorites'
        verbose_name = '收藏'
        verbose_name_plural = '收藏列表'
        unique_together = [('user', 'cs_question')]


class QuizDailyStats(models.Model):
    """
    quiz_daily_stats - 用户每日答题统计
    按天汇总，用于打卡、趋势图、热力图等
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name='daily_stats', verbose_name='用户')
    date = models.DateField(verbose_name='日期')
    total_answered = models.SmallIntegerField(default=0, verbose_name='答题数')
    correct_count = models.SmallIntegerField(default=0, verbose_name='答对数')
    time_spent_minutes = models.SmallIntegerField(default=0, verbose_name='学习时长（分钟）')

    # 各科分布（JSON）格式: {"ds": 10, "co": 5, "os": 8, "cn": 3}
    subject_breakdown = models.JSONField(default=dict, verbose_name='各科答题数分布')

    class Meta:
        db_table = 'quiz_daily_stats'
        verbose_name = '每日答题统计'
        verbose_name_plural = '每日答题统计'
        unique_together = [('user', 'date')]
        indexes = [
            models.Index(fields=['user', 'date']),
        ]

    def __str__(self):
        return f'{self.user} {self.date} 答{self.total_answered}题'


class QuestionNote(models.Model):
    """
    question_notes - 题目笔记（Markdown）
    用户针对某道题写的私有笔记，支持代码块
    同一用户同一题目只有一条笔记（upsert）
    """
    NOTE_TYPE_CHOICES = [
        ('question', '题目笔记'),
        ('essay', '随笔'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name='notes', verbose_name='用户')
    cs_question = models.ForeignKey('cs_questions.CsQuestion', on_delete=models.CASCADE,
                                     null=True, blank=True,
                                     related_name='notes', verbose_name='题目')
    note_type = models.CharField(max_length=20, choices=NOTE_TYPE_CHOICES,
                                  default='question', verbose_name='笔记类型')
    # 随笔可以有标题，题目笔记标题自动用"第X题"
    title = models.CharField(max_length=200, null=True, blank=True, verbose_name='标题（仅随笔）')
    # Markdown 内容
    content = models.TextField(default='', verbose_name='笔记内容（Markdown）')
    # 永远私有，后端不需要 is_public 字段

    # 笔记本功能（essay 类型）
    tags = models.CharField(max_length=500, default='', blank=True, verbose_name='标签（逗号分隔）')
    is_starred = models.BooleanField(default=False, verbose_name='是否置顶')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'question_notes'
        verbose_name = '笔记'
        verbose_name_plural = '笔记列表'
        indexes = [
            models.Index(fields=['user', 'note_type']),
            models.Index(fields=['user', 'cs_question']),
            models.Index(fields=['user', 'updated_at']),
            models.Index(fields=['user', 'is_starred']),
        ]
        # 同一用户同一题目只有一条题目笔记
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'cs_question'],
                name='unique_user_question_note',
                condition=models.Q(cs_question__isnull=False, note_type='question')
            ),
        ]

    def __str__(self):
        label = self.title or f'第{self.cs_question.display_number}题'
        return f'{self.user}: {label}'

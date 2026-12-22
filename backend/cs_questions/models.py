"""
cs_questions/models.py - 计算机专业题库模型
表名前缀: cs_
说明: cs = Computer Science，与未来其他专业（如 law_、med_、ee_）区分

408四科对应:
  - 数据结构 (data_structure)
  - 计算机组成原理 (computer_organization)
  - 操作系统 (operating_system)
  - 计算机网络 (computer_network)
"""
from django.db import models


# ──────────────────────────────────────────────
# 科目与章节
# ──────────────────────────────────────────────

class CsSubject(models.Model):
    """
    cs_subjects - 计算机科目表
    四科：数据结构、组成原理、操作系统、计算机网络
    未来其他专业新建同类表即可，如 law_subjects、med_subjects
    """
    SUBJECT_CODES = [
        ('ds', '数据结构'),
        ('co', '计算机组成原理'),
        ('os', '操作系统'),
        ('cn', '计算机网络'),
    ]

    code = models.CharField(max_length=10, unique=True, choices=SUBJECT_CODES,
                             verbose_name='科目代码')
    name = models.CharField(max_length=50, verbose_name='科目名称')
    description = models.TextField(null=True, blank=True, verbose_name='科目描述')
    icon = models.CharField(max_length=100, null=True, blank=True,
                             verbose_name='图标（前端用）')
    sort_order = models.SmallIntegerField(default=0, verbose_name='排序')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')

    class Meta:
        db_table = 'cs_subjects'
        verbose_name = '计算机科目'
        verbose_name_plural = '计算机科目列表'
        ordering = ['sort_order']

    def __str__(self):
        return self.name


class CsChapter(models.Model):
    """
    cs_chapters - 计算机章节表
    每个科目下的章节，如"第一章 线性表"
    """
    subject = models.ForeignKey(CsSubject, on_delete=models.CASCADE,
                                 related_name='chapters', verbose_name='所属科目')
    name = models.CharField(max_length=100, verbose_name='章节名称')
    chapter_no = models.SmallIntegerField(verbose_name='章节序号')
    description = models.TextField(null=True, blank=True, verbose_name='章节描述')
    sort_order = models.SmallIntegerField(default=0, verbose_name='排序')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')

    class Meta:
        db_table = 'cs_chapters'
        verbose_name = '计算机章节'
        verbose_name_plural = '计算机章节列表'
        ordering = ['subject', 'sort_order']
        unique_together = [('subject', 'chapter_no')]

    def __str__(self):
        return f'{self.subject.name} - {self.name}'


class CsKnowledgePoint(models.Model):
    """
    cs_knowledge_points - 知识点表
    用于智能推荐：答错某题→关联到具体知识点→推送相关题目
    """
    chapter = models.ForeignKey(CsChapter, on_delete=models.CASCADE,
                                 related_name='knowledge_points', verbose_name='所属章节')
    name = models.CharField(max_length=100, verbose_name='知识点名称')
    description = models.TextField(null=True, blank=True, verbose_name='知识点描述')
    weight = models.SmallIntegerField(default=1, verbose_name='考试权重（1-5）')

    class Meta:
        db_table = 'cs_knowledge_points'
        verbose_name = '计算机知识点'
        verbose_name_plural = '计算机知识点列表'

    def __str__(self):
        return f'{self.chapter} - {self.name}'


# ──────────────────────────────────────────────
# 题目
# ──────────────────────────────────────────────

class CsQuestion(models.Model):
    """
    cs_questions - 计算机题目表（核心表）
    存储408四科所有题目
    """
    QUESTION_TYPES = [
        ('single', '单选题'),
        ('multiple', '多选题'),
        ('judge', '判断题'),
        ('fill', '填空题'),
        ('short_answer', '简答题'),
        ('calculation', '计算题'),
    ]
    DIFFICULTY_LEVELS = [
        (1, '简单'),
        (2, '中等'),
        (3, '困难'),
        (4, '压轴'),
    ]
    SOURCE_TYPES = [
        ('real_exam', '历年真题'),
        ('simulation', '模拟题'),
        ('ugc', '用户贡献'),
        ('ai_generated', 'AI生成'),
    ]

    subject = models.ForeignKey(CsSubject, on_delete=models.CASCADE,
                                 related_name='questions', verbose_name='所属科目')
    chapter = models.ForeignKey(CsChapter, on_delete=models.SET_NULL,
                                 null=True, blank=True,
                                 related_name='questions', verbose_name='所属章节')
    knowledge_points = models.ManyToManyField(CsKnowledgePoint,
                                               blank=True,
                                               through='CsQuestionKnowledge',
                                               verbose_name='关联知识点')

    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES,
                                      default='single', verbose_name='题目类型')
    difficulty = models.SmallIntegerField(choices=DIFFICULTY_LEVELS,
                                           default=2, verbose_name='难度')
    source_type = models.CharField(max_length=20, choices=SOURCE_TYPES,
                                    default='simulation', verbose_name='题目来源')
    source_year = models.SmallIntegerField(null=True, blank=True,
                                            verbose_name='真题年份')

    # 题目内容
    content = models.TextField(verbose_name='题目内容')
    content_image = models.URLField(null=True, blank=True,
                                     verbose_name='题目图片URL（如有）')

    # 选项（JSON格式，单选/多选用）
    # 格式: {"A": "选项A内容", "B": "选项B内容", ...}
    options = models.JSONField(null=True, blank=True, verbose_name='选项')

    # 答案
    # 单选: "A"，多选: "AB"，判断: "T"/"F"，填空/简答: 文字
    answer = models.TextField(verbose_name='正确答案')
    answer_explanation = models.TextField(null=True, blank=True,
                                           verbose_name='官方解析')

    # 统计（定期汇总更新，不实时计算）
    attempt_count = models.IntegerField(default=0, verbose_name='答题次数')
    correct_count = models.IntegerField(default=0, verbose_name='答对次数')
    correct_rate = models.FloatField(default=0.0, verbose_name='正确率')

    # 管理
    is_published = models.BooleanField(default=False, verbose_name='是否发布')
    is_free = models.BooleanField(default=True, verbose_name='是否免费题目')

    # 题目序号（管理员可调整，用于展示如"第1题"）
    display_number = models.IntegerField(null=True, blank=True, verbose_name='展示序号',
        help_text='管理员可自由设置，如设为1则显示为"第1题"，留空则自动按插入顺序编号')
    contributed_by = models.ForeignKey(
        'users.User', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='contributed_questions', verbose_name='UGC贡献者'
    )
    review_status = models.CharField(
        max_length=20,
        choices=[('pending', '待审核'), ('approved', '已通过'), ('rejected', '已拒绝')],
        default='pending', verbose_name='审核状态'
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'cs_questions'
        verbose_name = '计算机题目'
        verbose_name_plural = '计算机题目列表'
        indexes = [
            models.Index(fields=['subject', 'difficulty']),
            models.Index(fields=['question_type']),
            models.Index(fields=['source_type', 'source_year']),
            models.Index(fields=['is_published']),
        ]

    def __str__(self):
        return f'[{self.subject.code.upper()}] {self.content[:40]}...'

    def save(self, *args, **kwargs):
        # 新建时自动分配序号（按科目内最大序号 +1）
        if self.pk is None and self.display_number is None:
            max_num = CsQuestion.objects.filter(subject=self.subject).aggregate(
                max_num=models.Max('display_number')
            )['max_num']
            self.display_number = (max_num or 0) + 1
        super().save(*args, **kwargs)

    @property
    def correct_rate_display(self):
        if self.attempt_count == 0:
            return '暂无数据'
        return f'{self.correct_rate:.1%}'


class CsQuestionKnowledge(models.Model):
    """
    cs_question_knowledge - 题目与知识点的关联表（多对多中间表）
    """
    question = models.ForeignKey(CsQuestion, on_delete=models.CASCADE)
    knowledge_point = models.ForeignKey(CsKnowledgePoint, on_delete=models.CASCADE)
    weight = models.SmallIntegerField(default=1, verbose_name='关联权重')

    class Meta:
        db_table = 'cs_question_knowledge'
        unique_together = [('question', 'knowledge_point')]


# ──────────────────────────────────────────────
# 题集 / 试卷
# ──────────────────────────────────────────────

class CsQuestionSet(models.Model):
    """
    cs_question_sets - 题集/试卷表
    用于：历年真题卷、专题练习、模拟卷等
    """
    SET_TYPES = [
        ('real_exam', '历年真题卷'),
        ('chapter', '章节练习'),
        ('simulation', '模拟试卷'),
        ('ai_custom', 'AI个性化练习'),
    ]

    title = models.CharField(max_length=100, verbose_name='题集名称')
    set_type = models.CharField(max_length=20, choices=SET_TYPES, verbose_name='题集类型')
    subject = models.ForeignKey(CsSubject, on_delete=models.SET_NULL,
                                 null=True, blank=True, verbose_name='所属科目（全科则为空）')
    description = models.TextField(null=True, blank=True, verbose_name='描述')
    year = models.SmallIntegerField(null=True, blank=True, verbose_name='年份（真题卷）')
    questions = models.ManyToManyField(CsQuestion, through='CsQuestionSetItem',
                                        verbose_name='题目列表')
    is_free = models.BooleanField(default=False, verbose_name='是否免费')
    is_published = models.BooleanField(default=False, verbose_name='是否发布')
    sort_order = models.SmallIntegerField(default=0, verbose_name='排序')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cs_question_sets'
        verbose_name = '题集'
        verbose_name_plural = '题集列表'

    def __str__(self):
        return self.title


class CsQuestionSetItem(models.Model):
    """
    cs_question_set_items - 题集与题目的关联表
    """
    question_set = models.ForeignKey(CsQuestionSet, on_delete=models.CASCADE)
    question = models.ForeignKey(CsQuestion, on_delete=models.CASCADE)
    sort_order = models.SmallIntegerField(default=0, verbose_name='题目序号')
    score = models.SmallIntegerField(default=2, verbose_name='本题分值')

    class Meta:
        db_table = 'cs_question_set_items'
        ordering = ['sort_order']
        unique_together = [('question_set', 'question')]

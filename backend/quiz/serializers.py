"""
quiz/serializers.py - 答题相关序列化器
"""
from rest_framework import serializers
from .models import QuizRecord, QuizMistake, QuizFavorite, QuizDailyStats, QuestionNote


class SubmitAnswerSerializer(serializers.Serializer):
    """提交答案请求体（兼容 question_id 和 cs_question_id 两种参数名）"""
    # 小程序传 question_id，后台脚本可传 cs_question_id，两者取其一
    question_id = serializers.IntegerField(required=False)
    cs_question_id = serializers.IntegerField(required=False)
    user_answer = serializers.CharField()
    is_correct = serializers.BooleanField(required=False, default=None, allow_null=True)
    time_spent = serializers.IntegerField(default=0, min_value=0)
    practice_mode = serializers.ChoiceField(
        choices=['free', 'chapter', 'exam', 'review'],
        default='free'
    )
    question_set_id = serializers.IntegerField(required=False, allow_null=True)

    def validate(self, data):
        # 统一取 question_id
        if not data.get('question_id') and not data.get('cs_question_id'):
            raise serializers.ValidationError('question_id 或 cs_question_id 不能同时为空')
        if not data.get('cs_question_id'):
            data['cs_question_id'] = data.get('question_id')
        return data


class QuizRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizRecord
        fields = ['id', 'cs_question_id', 'user_answer', 'is_correct',
                  'time_spent', 'practice_mode', 'created_at']


class QuizMistakeSerializer(serializers.ModelSerializer):
    """错题本"""
    question_content = serializers.CharField(source='cs_question.content', read_only=True)
    question_options = serializers.JSONField(source='cs_question.options', read_only=True)
    question_answer = serializers.CharField(source='cs_question.answer', read_only=True)
    question_explanation = serializers.CharField(source='cs_question.answer_explanation', read_only=True)
    subject_name = serializers.CharField(source='cs_question.subject.name', read_only=True)
    subject_code = serializers.CharField(source='cs_question.subject.code', read_only=True)
    difficulty = serializers.IntegerField(source='cs_question.difficulty', read_only=True)
    difficulty_display = serializers.CharField(source='cs_question.get_difficulty_display', read_only=True)
    display_number = serializers.IntegerField(source='cs_question.display_number', read_only=True)
    # 用户最近一次错误答案（从关联的答题记录获取）
    user_answer = serializers.SerializerMethodField()
    # 正确答案直接从 cs_question.answer 获取
    correct_answer = serializers.CharField(source='cs_question.answer', read_only=True)
    is_correct = serializers.SerializerMethodField()

    class Meta:
        model = QuizMistake
        fields = [
            'id', 'cs_question_id', 'display_number',
            'question_content', 'question_options', 'question_answer',
            'question_explanation',
            'subject_name', 'subject_code', 'difficulty', 'difficulty_display',
            'wrong_count', 'last_wrong_at', 'is_mastered',
            'user_note', 'user_answer', 'correct_answer', 'is_correct',
        ]

    def get_user_answer(self, obj):
        """获取用户最近一次错误答案"""
        # 使用 prefetched 的数据（如果视图中有预取）
        records = getattr(obj, '_prefetched_user_records', None)
        if records is None:
            records = obj.cs_question.quiz_records.filter(
                user=obj.user, is_correct=False
            ).order_by('-created_at')
        last_record = records.first()
        return last_record.user_answer if last_record else ''

    def get_is_correct(self, obj):
        # 错题本里的题默认是答错的
        return False


class QuizFavoriteSerializer(serializers.ModelSerializer):
    question_content = serializers.CharField(source='cs_question.content', read_only=True)
    subject_name = serializers.CharField(source='cs_question.subject.name', read_only=True)
    subject_code = serializers.CharField(source='cs_question.subject.code', read_only=True)
    difficulty = serializers.IntegerField(source='cs_question.difficulty', read_only=True)
    difficulty_display = serializers.CharField(source='cs_question.get_difficulty_display', read_only=True)
    display_number = serializers.IntegerField(source='cs_question.display_number', read_only=True)

    class Meta:
        model = QuizFavorite
        fields = ['id', 'cs_question_id', 'display_number', 'question_content', 'subject_name',
                  'subject_code', 'difficulty', 'difficulty_display',
                  'user_note', 'created_at']


class QuizDailyStatsSerializer(serializers.ModelSerializer):
    correct_rate = serializers.SerializerMethodField()

    class Meta:
        model = QuizDailyStats
        fields = ['date', 'total_answered', 'correct_count', 'correct_rate',
                  'time_spent_minutes', 'subject_breakdown']

    def get_correct_rate(self, obj):
        if obj.total_answered == 0:
            return 0.0
        return round(obj.correct_count / obj.total_answered, 3)


class QuestionNoteSerializer(serializers.ModelSerializer):
    """题目笔记序列化器"""
    subject_name = serializers.CharField(source='cs_question.subject.name', read_only=True, default='')
    subject_code = serializers.CharField(source='cs_question.subject.code', read_only=True, default='')
    display_number = serializers.IntegerField(source='cs_question.display_number', read_only=True, default=None)
    question_content = serializers.CharField(source='cs_question.content', read_only=True, default='')
    tags = serializers.CharField(required=False, default='', allow_blank=True)

    class Meta:
        model = QuestionNote
        fields = [
            'id', 'cs_question_id', 'note_type', 'title',
            'content', 'created_at', 'updated_at',
            'subject_name', 'subject_code', 'display_number', 'question_content',
            'tags', 'is_starred',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

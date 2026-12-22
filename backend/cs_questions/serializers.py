"""
cs_questions/serializers.py - 计算机题库序列化器
"""
from rest_framework import serializers
from .models import CsSubject, CsChapter, CsKnowledgePoint, CsQuestion, CsQuestionSet


class CsSubjectSerializer(serializers.ModelSerializer):
    question_count = serializers.SerializerMethodField()

    class Meta:
        model = CsSubject
        fields = ['id', 'code', 'name', 'description', 'icon', 'sort_order', 'question_count']

    def get_question_count(self, obj):
        return obj.questions.filter(is_published=True).count()


class CsChapterSerializer(serializers.ModelSerializer):
    class Meta:
        model = CsChapter
        fields = ['id', 'subject', 'name', 'chapter_no', 'sort_order']


class CsKnowledgePointSerializer(serializers.ModelSerializer):
    class Meta:
        model = CsKnowledgePoint
        fields = ['id', 'chapter', 'name', 'weight']


class CsQuestionListSerializer(serializers.ModelSerializer):
    """题目列表（不含答案，用于刷题场景）"""
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    chapter_name = serializers.CharField(source='chapter.name', read_only=True)
    difficulty_display = serializers.CharField(source='get_difficulty_display', read_only=True)
    question_type_display = serializers.CharField(source='get_question_type_display', read_only=True)

    class Meta:
        model = CsQuestion
        fields = [
            'id', 'display_number', 'subject_name', 'chapter_name',
            'question_type', 'question_type_display',
            'difficulty', 'difficulty_display',
            'source_type', 'source_year',
            'content', 'content_image', 'options',
            'is_free', 'correct_rate',
        ]


class CsQuestionDetailSerializer(serializers.ModelSerializer):
    """题目详情（含答案，用户提交答案后返回）"""
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    chapter_name = serializers.CharField(source='chapter.name', read_only=True)
    difficulty_display = serializers.CharField(source='get_difficulty_display', read_only=True)

    class Meta:
        model = CsQuestion
        fields = [
            'id', 'subject_name', 'chapter_name',
            'question_type', 'difficulty', 'difficulty_display',
            'content', 'content_image', 'options',
            'answer', 'answer_explanation',
            'attempt_count', 'correct_rate',
        ]


class CsQuestionSetSerializer(serializers.ModelSerializer):
    question_count = serializers.SerializerMethodField()

    class Meta:
        model = CsQuestionSet
        fields = [
            'id', 'title', 'set_type', 'subject', 'description',
            'year', 'is_free', 'question_count', 'sort_order',
        ]

    def get_question_count(self, obj):
        return obj.questions.count()

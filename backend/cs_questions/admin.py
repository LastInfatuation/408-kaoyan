"""
cs_questions/admin.py - 后台管理配置
"""
from django.contrib import admin
from .models import CsSubject, CsChapter, CsKnowledgePoint, CsQuestion, CsQuestionSet


@admin.register(CsSubject)
class CsSubjectAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'sort_order', 'is_active']
    list_editable = ['sort_order', 'is_active']


@admin.register(CsChapter)
class CsChapterAdmin(admin.ModelAdmin):
    list_display = ['subject', 'chapter_no', 'name', 'is_active']
    list_filter = ['subject']
    list_editable = ['is_active']


@admin.register(CsQuestion)
class CsQuestionAdmin(admin.ModelAdmin):
    list_display = ['id', 'subject', 'chapter', 'question_type', 'difficulty',
                    'source_type', 'source_year', 'is_published', 'is_free', 'review_status']
    list_filter = ['subject', 'question_type', 'difficulty', 'source_type', 'is_published', 'review_status']
    list_editable = ['is_published', 'is_free', 'review_status']
    search_fields = ['content']
    readonly_fields = ['attempt_count', 'correct_count', 'correct_rate', 'created_at', 'updated_at']

    fieldsets = (
        ('基本信息', {'fields': ('subject', 'chapter', 'question_type', 'difficulty',
                              'source_type', 'source_year', 'is_free', 'is_published')}),
        ('题目内容', {'fields': ('content', 'content_image', 'options', 'answer')}),
        ('解析', {'fields': ('answer_explanation',)}),
        ('UGC审核', {'fields': ('contributed_by', 'review_status')}),
        ('统计', {'fields': ('attempt_count', 'correct_count', 'correct_rate')}),
        ('时间', {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(CsQuestionSet)
class CsQuestionSetAdmin(admin.ModelAdmin):
    list_display = ['title', 'set_type', 'subject', 'year', 'is_free', 'is_published']
    list_filter = ['set_type', 'subject', 'is_published']
    list_editable = ['is_published', 'is_free']

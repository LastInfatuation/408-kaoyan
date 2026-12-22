"""
quiz/admin.py
"""
from django.contrib import admin
from .models import QuizRecord, QuizMistake, QuizFavorite, QuizDailyStats, QuestionNote


@admin.register(QuizRecord)
class QuizRecordAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'cs_question_id', 'is_correct', 'practice_mode', 'created_at']
    list_filter = ['is_correct', 'practice_mode', 'created_at']
    readonly_fields = ['created_at']


@admin.register(QuizMistake)
class QuizMistakeAdmin(admin.ModelAdmin):
    list_display = ['user', 'cs_question_id', 'wrong_count', 'is_mastered', 'last_wrong_at']
    list_filter = ['is_mastered']
    search_fields = ['user__nickname']


@admin.register(QuizDailyStats)
class QuizDailyStatsAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'total_answered', 'correct_count', 'time_spent_minutes']
    list_filter = ['date']


@admin.register(QuestionNote)
class QuestionNoteAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'note_type', 'cs_question_id', 'title', 'updated_at']
    list_filter = ['note_type']
    search_fields = ['user__nickname', 'content']
    readonly_fields = ['created_at', 'updated_at']

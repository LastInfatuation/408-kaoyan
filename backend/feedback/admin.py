"""
feedback/admin.py - 反馈管理后台
"""
from django.contrib import admin
from .models import FeedbackConversation, FeedbackMessage


@admin.register(FeedbackMessage)
class FeedbackMessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'conversation', 'sender_type', 'sender_name', 'content_short', 'is_read', 'created_at']
    list_filter = ['sender_type', 'is_read', 'created_at']
    search_fields = ['sender_name', 'content']
    readonly_fields = ['conversation', 'sender_type', 'sender_name', 'content', 'created_at']
    ordering = ['-created_at']

    def content_short(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_short.short_description = '消息内容'


@admin.register(FeedbackConversation)
class FeedbackConversationAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'admin_status', 'message_count', 'created_at', 'updated_at']
    list_filter = ['admin_status', 'created_at']
    search_fields = ['user__username', 'user__nickname']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-updated_at']

    def message_count(self, obj):
        return obj.messages.count()
    message_count.short_description = '消息数'

    def response_change(self, request, obj):
        # 在Django Admin修改会话状态后，可以直接添加回复
        return super().response_change(request, obj)

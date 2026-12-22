"""
feedback/urls.py - 反馈路由
"""
from django.urls import path
from . import views

urlpatterns = [
    # 会话（获取历史 + 发送消息）
    path('conversation/', views.feedback_conversation, name='feedback-conversation'),
    # 标记已读
    path('mark-read/', views.feedback_mark_read, name='feedback-mark-read'),
    # 未读数
    path('unread-count/', views.feedback_unread_count, name='feedback-unread-count'),
]

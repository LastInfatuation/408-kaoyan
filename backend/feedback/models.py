"""
feedback/models.py - 用户反馈消息模型
"""
from django.db import models
from django.conf import settings


class FeedbackConversation(models.Model):
    """
    feedback_conversations - 用户反馈会话
    每个用户只有一个会话（简化逻辑）
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='feedback_conversation',
        verbose_name='用户'
    )
    # 管理员的备注（如"已处理"、"待跟进"）
    admin_status = models.CharField(
        max_length=20,
        choices=[
            ('open', '待处理'),
            ('replied', '已回复'),
            ('resolved', '已解决'),
            ('closed', '已关闭'),
        ],
        default='open',
        verbose_name='处理状态'
    )
    # 会话创建时间
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    # 最后一条消息时间
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'feedback_conversations'
        verbose_name = '反馈会话'
        verbose_name_plural = '反馈会话列表'

    def __str__(self):
        return f'反馈会话 - {self.user}'


class FeedbackMessage(models.Model):
    """
    feedback_messages - 反馈消息
    支持用户发消息、管理员回复
    sender_type: 'user' 或 'admin'
    """
    SENDER_TYPES = [
        ('user', '用户'),
        ('admin', '管理员'),
    ]

    conversation = models.ForeignKey(
        FeedbackConversation,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name='所属会话'
    )
    sender_type = models.CharField(
        max_length=10,
        choices=SENDER_TYPES,
        verbose_name='发送者类型'
    )
    # 如果是用户消息，记录用户名；如果是管理员，存"客服"
    sender_name = models.CharField(max_length=100, verbose_name='发送者昵称')
    content = models.TextField(verbose_name='消息内容')
    # 是否已读（仅对用户消息有意义）
    is_read = models.BooleanField(default=False, verbose_name='是否已读')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='发送时间')

    class Meta:
        db_table = 'feedback_messages'
        verbose_name = '反馈消息'
        verbose_name_plural = '反馈消息列表'
        ordering = ['created_at']  # 按时间正序

    def __str__(self):
        return f'[{self.sender_name}] {self.content[:30]}'

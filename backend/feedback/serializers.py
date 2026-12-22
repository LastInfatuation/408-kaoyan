"""
feedback/serializers.py - 反馈序列化器
"""
from rest_framework import serializers
from .models import FeedbackConversation, FeedbackMessage


class FeedbackMessageSerializer(serializers.ModelSerializer):
    """反馈消息序列化器"""
    class Meta:
        model = FeedbackMessage
        fields = ['id', 'sender_type', 'sender_name', 'content', 'is_read', 'created_at']
        read_only_fields = ['id', 'sender_type', 'sender_name', 'created_at']


class FeedbackConversationSerializer(serializers.ModelSerializer):
    """反馈会话序列化器（包含消息列表）"""
    messages = FeedbackMessageSerializer(many=True, read_only=True)
    unread_count = serializers.SerializerMethodField()

    class Meta:
        model = FeedbackConversation
        fields = ['id', 'admin_status', 'created_at', 'updated_at', 'messages', 'unread_count']
        read_only_fields = ['id', 'admin_status', 'created_at', 'updated_at']

    def get_unread_count(self, obj):
        """未读消息数（用户消息中管理员未读的）"""
        return obj.messages.filter(sender_type='admin', is_read=False).count()


class FeedbackSendSerializer(serializers.Serializer):
    """发送反馈消息"""
    content = serializers.CharField(min_length=1, max_length=2000)

    def validate_content(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("消息内容不能为空")
        return value

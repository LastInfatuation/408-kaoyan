"""
feedback/views.py - 反馈API视图
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone

from .models import FeedbackConversation, FeedbackMessage
from .serializers import (
    FeedbackConversationSerializer,
    FeedbackSendSerializer,
)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def feedback_conversation(request):
    """
    GET  - 获取当前用户的反馈会话（含消息历史）
    POST - 用户发送一条反馈消息
    """
    user = request.user

    if request.method == 'GET':
        # 获取或创建会话
        conversation, _ = FeedbackConversation.objects.get_or_create(user=user)
        serializer = FeedbackConversationSerializer(conversation)
        return Response(serializer.data)

    # POST: 发送消息
    serializer = FeedbackSendSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    content = serializer.validated_data['content']

    # 确保会话存在
    conversation, _ = FeedbackConversation.objects.get_or_create(user=user)

    # 创建消息
    message = FeedbackMessage.objects.create(
        conversation=conversation,
        sender_type='user',
        sender_name=user.username or user.nickname or user.display_name or f'用户{user.id}',
        content=content
    )

    # 更新会话状态
    conversation.admin_status = 'open'
    conversation.save()

    return Response(FeedbackConversationSerializer(conversation).data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def feedback_mark_read(request):
    """
    POST - 将管理员消息标记为已读
    """
    conversation = FeedbackConversation.objects.filter(user=request.user).first()
    if not conversation:
        return Response({'error': '会话不存在'}, status=status.HTTP_404_NOT_FOUND)

    # 标记所有管理员消息为已读
    updated = FeedbackMessage.objects.filter(
        conversation=conversation,
        sender_type='admin',
        is_read=False
    ).update(is_read=True)

    return Response({'updated': updated})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def feedback_unread_count(request):
    """
    GET - 获取未读消息数（用于显示红点）
    """
    conversation = FeedbackConversation.objects.filter(user=request.user).first()
    if not conversation:
        return Response({'unread_count': 0})

    unread = conversation.messages.filter(sender_type='admin', is_read=False).count()
    return Response({'unread_count': unread})

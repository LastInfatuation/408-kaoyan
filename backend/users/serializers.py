"""
users/serializers.py - 用户相关序列化器
"""
import re
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.cache import cache

User = get_user_model()


class UserProfileSerializer(serializers.ModelSerializer):
    """用户个人信息（对外展示）"""

    class Meta:
        model = User
        fields = [
            'id', 'uid', 'nickname', 'avatar_url', 'phone',
            'school', 'target_score',
            'is_vip', 'vip_expire_at',
            'total_questions_answered', 'correct_rate',
            'streak_days', 'last_active_date',
            'created_at',
        ]
        read_only_fields = [
            'id', 'uid', 'is_vip', 'vip_expire_at',
            'total_questions_answered', 'correct_rate',
            'streak_days',
        ]
        extra_kwargs = {
            'nickname': {'required': False, 'allow_blank': True, 'allow_null': True},
            'avatar_url': {'required': False, 'allow_blank': True, 'allow_null': True},
            'phone': {'required': False, 'allow_blank': True, 'allow_null': True},
            'school': {'required': False, 'allow_blank': True, 'allow_null': True},
            'target_score': {'required': False, 'allow_null': True},
        }


class WechatLoginSerializer(serializers.Serializer):
    """微信登录请求"""
    code = serializers.CharField(max_length=200, help_text='微信临时登录code')
    nickname = serializers.CharField(max_length=50, required=False, allow_blank=True)
    avatar_url = serializers.URLField(required=False, allow_blank=True)


class SendCodeSerializer(serializers.Serializer):
    """发送验证码请求"""
    email = serializers.EmailField(help_text='邮箱地址')
    purpose = serializers.ChoiceField(
        choices=['register', 'reset_password', 'bind'],
        help_text='用途：register / reset_password / bind'
    )
    # 注：邮箱允许重复，不再检查是否已存在


class EmailRegisterSerializer(serializers.Serializer):
    """邮箱注册请求"""
    email = serializers.EmailField(help_text='邮箱地址')
    code = serializers.CharField(max_length=6, min_length=6, help_text='验证码')
    password = serializers.CharField(write_only=True, help_text='密码', min_length=6)
    nickname = serializers.CharField(max_length=50, required=False, allow_blank=True,
                                     help_text='昵称（可选）')
    # 注：邮箱允许重复，多个用户可用同一邮箱


class EmailLoginSerializer(serializers.Serializer):
    """邮箱登录请求"""
    email = serializers.EmailField(help_text='邮箱地址')
    password = serializers.CharField(write_only=True, help_text='密码')

"""
users/views.py - 用户相关API视图
"""
import os
import re
import uuid
import random
import string
import requests
import logging
import smtplib
import threading
from email.mime.text import MIMEText
from email.header import Header
from datetime import datetime, timedelta

from django.conf import settings
from django.utils import timezone
from django.template.loader import render_to_string
from django.core.cache import cache
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser
from rest_framework.authtoken.models import Token

from .models import User, EmailCode
from .serializers import (
    UserProfileSerializer, WechatLoginSerializer,
    SendCodeSerializer, EmailRegisterSerializer, EmailLoginSerializer,
)

logger = logging.getLogger('kaoyan')


# ══════════════════════════════════════════════════════
# 邮箱登录 / 注册
# ══════════════════════════════════════════════════════

def _send_email_code(email: str, code: str, purpose: str) -> tuple[bool, str]:
    """发送验证码邮件，返回 (成功, 错误信息)"""
    if not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD:
        return False, '邮件服务未配置'

    try:
        # 邮件内容
        purpose_text = {'register': '注册', 'reset_password': '找回密码', 'bind': '绑定邮箱'}.get(purpose, '验证')
        subject = f'【408考研刷题】您的{purpose_text}验证码'

        body = f'''
<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 480px; margin: 0 auto; padding: 32px 24px; background: #f9fafb; border-radius: 12px;">
  <div style="background: linear-gradient(135deg, #409eff, #3078cc); padding: 24px 32px; border-radius: 12px 12px 0 0; text-align: center;">
    <h1 style="color: white; margin: 0; font-size: 22px; font-weight: 600;">408 考研刷题平台</h1>
  </div>
  <div style="background: white; padding: 32px; border-radius: 0 0 12px 12px; border: 1px solid #e8e8e8; border-top: none;">
    <p style="color: #333; font-size: 15px; margin: 0 0 16px;">您好，</p>
    <p style="color: #333; font-size: 15px; margin: 0 0 24px;">您正在{purpose_text}，验证码为：</p>
    <div style="background: #f0f7ff; border: 2px dashed #409eff; border-radius: 8px; padding: 20px; text-align: center; margin-bottom: 24px;">
      <span style="font-size: 32px; font-weight: 700; color: #409eff; letter-spacing: 8px;">{code}</span>
    </div>
    <p style="color: #666; font-size: 13px; margin: 0 0 8px;">验证码 {settings.EMAIL_CODE_EXPIRE_MINUTES} 分钟内有效，请尽快完成验证。</p>
    <p style="color: #ff4d4f; font-size: 13px; margin: 0;">如非本人操作，请忽略此邮件。</p>
    <hr style="border: none; border-top: 1px solid #eee; margin: 24px 0 20px;">
    <p style="color: #999; font-size: 12px; text-align: center; margin: 0;">— 408考研刷题平台</p>
  </div>
</div>
'''

        msg = MIMEText(body, 'html', 'utf-8')
        msg['Subject'] = Header(subject, 'utf-8')
        # QQ邮箱要求From必须是纯邮箱地址
        msg['From'] = settings.EMAIL_HOST_USER
        msg['To'] = email

        # 发送（增加超时到60秒，适应不稳定的网络环境）
        with smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT, timeout=60) as server:
            server.ehlo()
            if settings.EMAIL_USE_TLS:
                server.starttls()
                server.ehlo()
            server.login(settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD)
            server.sendmail(settings.EMAIL_HOST_USER, [email], msg.as_string())

        return True, ''
    except smtplib.SMTPAuthenticationError:
        return False, '邮箱账号或授权码错误，请检查配置'
    except smtplib.SMTPRecipientsRefused:
        return False, '邮箱地址无效，请检查后重试'
    except Exception as e:
        logger.error(f'发送邮件失败: {e}')
        return False, f'邮件发送失败: {str(e)}'


def _generate_code(length=6):
    """生成纯数字验证码"""
    return ''.join(random.choices(string.digits, k=length))


@api_view(['POST'])
@permission_classes([AllowAny])
def send_code(request):
    """
    POST /api/users/send-code/
    发送邮箱验证码（异步，后台线程发送）
    """
    serializer = SendCodeSerializer(data=request.data)
    if not serializer.is_valid():
        # 统一返回第一个错误消息
        errors = serializer.errors
        first_field = list(errors.keys())[0]
        first_msg = errors[first_field][0] if isinstance(errors[first_field], list) else str(errors[first_field])
        return Response({'error': first_msg}, status=status.HTTP_400_BAD_REQUEST)

    email = serializer.validated_data['email']
    purpose = serializer.validated_data['purpose']

    # 冷却检查（60秒内不能重复发）
    cache_key = f'email_code_cooldown_{email}'
    cached_ttl = cache.get(cache_key)
    if cached_ttl is not None:
        return Response(
            {'error': '发送太频繁，请60秒后再试'},
            status=status.HTTP_429_TOO_MANY_REQUESTS
        )

    # 先上锁（发邮件前就锁，防止并发请求穿透）
    cache.set(cache_key, '1', settings.EMAIL_CODE_COOLDOWN_SECONDS)

    # 生成验证码
    code = _generate_code()
    expire_at = timezone.now() + timedelta(minutes=settings.EMAIL_CODE_EXPIRE_MINUTES)

    # 存入数据库
    EmailCode.objects.create(
        email=email,
        code=code,
        purpose=purpose,
        expire_at=expire_at,
    )

    # 后台线程异步发送邮件，不阻塞HTTP请求
    def _send_async():
        ok, err = _send_email_code(email, code, purpose)
        if not ok:
            # 发件失败解锁，用户可以立即重试
            cache.delete(cache_key)
            logger.warning(f'异步发送邮件失败 [{email}]: {err}')

    thread = threading.Thread(target=_send_async, daemon=True)
    thread.start()

    return Response({'message': f'验证码已发送到 {email}，请查收'})


@api_view(['POST'])
@permission_classes([AllowAny])
def email_register(request):
    """
    POST /api/users/register/email/
    邮箱注册
    """
    serializer = EmailRegisterSerializer(data=request.data)
    if not serializer.is_valid():
        # 统一返回第一个错误消息
        errors = serializer.errors
        first_field = list(errors.keys())[0]
        first_msg = errors[first_field][0] if isinstance(errors[first_field], list) else str(errors[first_field])
        return Response({'error': first_msg}, status=status.HTTP_400_BAD_REQUEST)

    email = serializer.validated_data['email']
    code = serializer.validated_data['code']
    password = serializer.validated_data['password']
    nickname = serializer.validated_data.get('nickname', '')

    # 校验验证码
    valid_code = EmailCode.objects.filter(
        email=email,
        code=code,
        purpose='register',
        is_used=False,
        expire_at__gt=timezone.now(),
    ).order_by('-created_at').first()

    if not valid_code:
        return Response({'error': '验证码无效或已过期，请重新获取'}, status=status.HTTP_400_BAD_REQUEST)

    # 标记已使用
    valid_code.is_used = True
    valid_code.save(update_fields=['is_used'])

    # 创建用户
    username = f'user_{uuid.uuid4().hex[:12]}'
    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        nickname=nickname or email.split('@')[0],
    )

    # 新用户赠送3个月VIP
    user.is_vip = True
    user.vip_expire_at = timezone.now() + timedelta(days=90)
    user.save(update_fields=['is_vip', 'vip_expire_at'])

    # 生成Token
    token, _ = Token.objects.get_or_create(user=user)

    logger.info(f'邮箱注册成功: email={email}')
    return Response({
        'token': token.key,
        'user': UserProfileSerializer(user).data,
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def email_login(request):
    """
    POST /api/users/login/email/
    邮箱登录
    """
    serializer = EmailLoginSerializer(data=request.data)
    if not serializer.is_valid():
        errors = serializer.errors
        first_field = list(errors.keys())[0]
        first_msg = errors[first_field][0] if isinstance(errors[first_field], list) else str(errors[first_field])
        return Response({'error': first_msg}, status=status.HTTP_400_BAD_REQUEST)

    email = serializer.validated_data['email']
    password = serializer.validated_data['password']

    # 查找用户（邮箱允许重复，取最新注册的一个）
    matching_users = User.objects.filter(email=email)
    if not matching_users.exists():
        return Response({'error': '邮箱或密码错误'}, status=status.HTTP_401_UNAUTHORIZED)

    if matching_users.count() > 1:
        logger.warning(f'邮箱 {email} 存在多个账户，取最新注册的一个登录')

    user = matching_users.order_by('-created_at').first()

    # 验证密码
    if not user.check_password(password):
        return Response({'error': '邮箱或密码错误'}, status=status.HTTP_401_UNAUTHORIZED)

    # 检查VIP是否过期
    if user.is_vip and user.vip_expire_at and user.vip_expire_at < timezone.now():
        user.is_vip = False
        user.save(update_fields=['is_vip'])

    token, _ = Token.objects.get_or_create(user=user)

    return Response({
        'token': token.key,
        'user': UserProfileSerializer(user).data,
    })


# ══════════════════════════════════════════════════════
# 微信小程序登录（保留）
# ══════════════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([AllowAny])
def wechat_login(request):
    """
    POST /api/users/login/wechat/
    微信小程序登录：用code换openid，创建或更新用户，返回Token
    """
    serializer = WechatLoginSerializer(data=request.data)
    if not serializer.is_valid():
        errors = serializer.errors
        first_field = list(errors.keys())[0]
        first_msg = errors[first_field][0] if isinstance(errors[first_field], list) else str(errors[first_field])
        return Response({'error': first_msg}, status=status.HTTP_400_BAD_REQUEST)

    code = serializer.validated_data['code']

    wx_url = 'https://api.weixin.qq.com/sns/jscode2session'
    params = {
        'appid': settings.WECHAT_APPID,
        'secret': settings.WECHAT_SECRET,
        'js_code': code,
        'grant_type': 'authorization_code',
    }
    try:
        wx_resp = requests.get(wx_url, params=params, timeout=5)
        wx_data = wx_resp.json()
    except Exception as e:
        logger.error(f'微信登录请求失败: {e}')
        return Response({'error': '微信服务连接失败'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

    if 'errcode' in wx_data:
        return Response({'error': f'微信登录失败: {wx_data.get("errmsg", "code无效或已过期")}'},
                        status=status.HTTP_400_BAD_REQUEST)

    openid = wx_data.get('openid')
    union_id = wx_data.get('unionid')

    if not openid:
        return Response({'error': '获取openid失败'}, status=status.HTTP_400_BAD_REQUEST)

    user, created = User.objects.get_or_create(
        openid=openid,
        defaults={
            'username': f'wx_{openid[:16]}',
            'union_id': union_id,
            'nickname': serializer.validated_data.get('nickname', ''),
            'avatar_url': serializer.validated_data.get('avatar_url', ''),
        }
    )

    if created:
        user.is_vip = True
        user.vip_expire_at = timezone.now() + timedelta(days=90)
        user.save(update_fields=['is_vip', 'vip_expire_at'])
        logger.info(f'新用户注册并赠送3个月VIP: openid={openid[:8]}...')

    if not created and serializer.validated_data.get('nickname'):
        user.nickname = serializer.validated_data.get('nickname', user.nickname)
        user.avatar_url = serializer.validated_data.get('avatar_url', user.avatar_url)
        if union_id and not user.union_id:
            user.union_id = union_id
        user.save(update_fields=['nickname', 'avatar_url', 'union_id'])

    if user.is_vip and user.vip_expire_at and user.vip_expire_at < timezone.now():
        user.is_vip = False
        user.save(update_fields=['is_vip'])

    token, _ = Token.objects.get_or_create(user=user)

    return Response({
        'token': token.key,
        'is_new_user': created,
        'user': UserProfileSerializer(user).data,
    })


# ══════════════════════════════════════════════════════
# 个人资料（保留）
# ══════════════════════════════════════════════════════

@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    """
    GET /api/users/profile/   - 获取个人信息
    PATCH /api/users/profile/ - 更新个人信息（仅昵称、头像、手机号）
    """
    if request.method == 'GET':
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)

    allowed_fields = {'nickname', 'avatar_url', 'phone', 'school', 'target_score'}
    data = {k: v for k, v in request.data.items() if k in allowed_fields}
    # target_score 特殊处理：空字符串转 None
    if 'target_score' in data and data['target_score'] in ('', None):
        data['target_score'] = None
    serializer = UserProfileSerializer(request.user, data=data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    errors = serializer.errors
    first_field = list(errors.keys())[0]
    first_msg = errors[first_field][0] if isinstance(errors[first_field], list) else str(errors[first_field])
    return Response({'error': first_msg}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser])
def upload_avatar(request):
    """
    POST /api/users/profile/avatar/
    上传用户头像
    """
    avatar_file = request.FILES.get('avatar')
    if not avatar_file:
        return Response({'error': '未收到头像文件'}, status=status.HTTP_400_BAD_REQUEST)

    if avatar_file.size > 2 * 1024 * 1024:
        return Response({'error': '头像不能超过2MB'}, status=status.HTTP_400_BAD_REQUEST)

    upload_dir = os.path.join(settings.BASE_DIR, 'static', 'avatars')
    os.makedirs(upload_dir, exist_ok=True)

    ext = os.path.splitext(avatar_file.name)[1] or '.png'
    filename = f"{request.user.id}_{uuid.uuid4().hex[:8]}{ext}"
    filepath = os.path.join(upload_dir, filename)

    with open(filepath, 'wb+') as f:
        for chunk in avatar_file.chunks():
            f.write(chunk)

    avatar_url = f"/static/avatars/{filename}"
    request.user.avatar_url = avatar_url
    request.user.save(update_fields=['avatar_url'])

    return Response({'avatar_url': avatar_url})


# ══════════════════════════════════════════════════════
# 找回密码 / 修改密码
# ══════════════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([AllowAny])
def reset_password(request):
    """
    POST /api/users/reset-password/
    邮箱验证码方式重置密码（用于"忘记密码"场景，无需登录）
    请求体: { "email": "...", "code": "...", "password": "..." }
    """
    email = request.data.get('email', '').strip()
    code = request.data.get('code', '').strip()
    password = request.data.get('password', '')

    if not email or not code or not password:
        return Response({'error': '邮箱、验证码、新密码均不能为空'}, status=status.HTTP_400_BAD_REQUEST)

    if len(password) < 6:
        return Response({'error': '密码至少6位'}, status=status.HTTP_400_BAD_REQUEST)

    # 校验验证码
    valid_code = EmailCode.objects.filter(
        email=email,
        code=code,
        purpose='reset_password',
        is_used=False,
        expire_at__gt=timezone.now(),
    ).order_by('-created_at').first()

    if not valid_code:
        return Response({'error': '验证码无效或已过期，请重新获取'}, status=status.HTTP_400_BAD_REQUEST)

    # 标记已使用
    valid_code.is_used = True
    valid_code.save(update_fields=['is_used'])

    # 查找用户（允许重复邮箱，取最新）
    matching_users = User.objects.filter(email=email).order_by('-created_at')
    if not matching_users.exists():
        return Response({'error': '该邮箱尚未注册'}, status=status.HTTP_400_BAD_REQUEST)

    user = matching_users.first()
    user.set_password(password)
    user.save(update_fields=['password'])

    logger.info(f'密码重置成功: email={email}')
    return Response({'message': '密码已重置，请使用新密码登录'})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password(request):
    """
    POST /api/users/change-password/
    已登录用户修改密码（需提供旧密码）
    请求体: { "old_password": "...", "password": "..." }
    """
    old_password = request.data.get('old_password', '')
    new_password = request.data.get('password', '')

    if not old_password or not new_password:
        return Response({'error': '旧密码和新密码均不能为空'}, status=status.HTTP_400_BAD_REQUEST)

    if len(new_password) < 6:
        return Response({'error': '新密码至少6位'}, status=status.HTTP_400_BAD_REQUEST)

    if not request.user.check_password(old_password):
        return Response({'error': '旧密码错误'}, status=status.HTTP_400_BAD_REQUEST)

    request.user.set_password(new_password)
    request.user.save(update_fields=['password'])

    # 让旧 Token 失效，重新生成
    Token.objects.filter(user=request.user).delete()
    new_token = Token.objects.create(user=request.user)

    logger.info(f'密码修改成功: user_id={request.user.id}')
    return Response({
        'message': '密码已修改，请使用新密码重新登录',
        'token': new_token.key,
    })

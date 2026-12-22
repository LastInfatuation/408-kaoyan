"""
kaoyan_backend/urls.py - 主路由
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include, re_path
from django.http import FileResponse, HttpResponseNotFound
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

import os


def serve_avatar(request, filename):
    """直接服务头像文件，绕过 staticfiles 机制"""
    avatar_dir = os.path.join(settings.BASE_DIR, 'static', 'avatars')
    filepath = os.path.join(avatar_dir, filename)
    # 安全检查：防止路径遍历
    if not os.path.abspath(filepath).startswith(os.path.abspath(avatar_dir)):
        return HttpResponseNotFound()
    if not os.path.isfile(filepath):
        return HttpResponseNotFound()
    # 根据扩展名设置content_type
    import mimetypes
    content_type = mimetypes.guess_type(filename)[0] or 'application/octet-stream'
    return FileResponse(open(filepath, 'rb'), content_type=content_type)


@api_view(['GET'])
@permission_classes([AllowAny])
@throttle_classes([])  # 健康检查豁免限流，避免 Redis 未启动时报错
def health_check(request):
    """GET /api/health/ - 服务健康检查"""
    redis_status = 'connected' if getattr(settings, '_REDIS_AVAILABLE', False) else 'degraded (using local cache)'
    return Response({
        'status': 'ok',
        'service': '考研408刷题后端',
        'cache': redis_status,
    })


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/health/', health_check, name='health-check'),
    path('api/users/', include('users.urls')),
    path('api/cs/', include('cs_questions.urls')),
    path('api/quiz/', include('quiz.urls')),
    path('api/leaderboard/', include('leaderboard.urls')),
    path('api/feedback/', include('feedback.urls')),
    # 头像文件直接路由
    re_path(r'^static/avatars/(?P<filename>[^/]+)$', serve_avatar, name='serve-avatar'),
]

# 开发模式：服务媒体文件
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

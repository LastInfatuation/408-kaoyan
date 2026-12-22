"""
Leaderboard 视图 - 刷题榜 API
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q

from .models import LeaderboardConfig
from .serializers import (
    LeaderboardConfigSerializer,
    LeaderboardUserSerializer,
    MyLeaderboardConfigSerializer,
    JoinLeaderboardSerializer,
    UpdateConfigSerializer,
)
from .scoring import calculate_user_score, update_all_ranks


@api_view(['GET'])
@permission_classes([])  # 允许任何人查看榜单
def leaderboard_list(request):
    """
    GET /leaderboard/
    获取刷题榜单列表（分页）
    允许匿名访问
    """
    page = int(request.query_params.get('page', 1))
    page_size = int(request.query_params.get('page_size', 20))
    offset = (page - 1) * page_size

    qs = LeaderboardConfig.objects.filter(
        is_joined=True
    ).select_related('user').order_by('-total_score')

    total = qs.count()
    results = LeaderboardUserSerializer(qs[offset:offset + page_size], many=True).data

    # 补充排名（本地计算）
    for i, item in enumerate(results):
        item['rank'] = offset + i + 1

    return Response({
        'total': total,
        'page': page,
        'page_size': page_size,
        'results': results,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_config(request):
    """
    GET /leaderboard/me/
    获取我的榜单配置（需要登录）
    """
    config, _ = LeaderboardConfig.objects.get_or_create(
        user=request.user,
        defaults={'is_joined': False}
    )

    # 如果已上榜，更新评分
    if config.is_joined:
        config.total_score = calculate_user_score(request.user)
        config.save(update_fields=['total_score', 'updated_at'])

    return Response(MyLeaderboardConfigSerializer(config).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def join_leaderboard(request):
    """
    POST /leaderboard/join/
    参与榜单

    规则：
    - 之前参与过（曾上榜）：化名沿用已有，不允许重新设置（7天限制）
    - 从未参与过：必须提供 display_name
    - 隐私设置可以随时修改
    """
    from django.utils import timezone

    config, created = LeaderboardConfig.objects.get_or_create(
        user=request.user,
        defaults={
            'is_joined': True,
            'display_name': request.data.get('display_name', ''),
            'show_avatar': request.data.get('show_avatar', True),
            'show_school': request.data.get('show_school', True),
            'show_target': request.data.get('show_target', True),
            'joined_at': timezone.now(),
        }
    )

    if config.is_joined:
        return Response(
            {'error': '你已经参与榜单了'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # 再次参与：用已有的化名（不理会前端传的新化名）
    # 只有从未设置过化名（首次创建）才允许传 display_name
    if not config.display_name:
        display_name = request.data.get('display_name', '').strip()
        if not display_name or len(display_name) < 2:
            return Response(
                {'error': '请设置上榜化名（2-20字符）'},
                status=status.HTTP_400_BAD_REQUEST
            )
        if len(display_name) > 20:
            return Response(
                {'error': '上榜化名不能超过20字符'},
                status=status.HTTP_400_BAD_REQUEST
            )
        config.display_name = display_name
        config.name_changed_at = timezone.now()

    # 更新隐私设置（可以随时改）
    if 'show_avatar' in request.data:
        config.show_avatar = request.data.get('show_avatar', True)
    if 'show_school' in request.data:
        config.show_school = request.data.get('show_school', True)
    if 'show_target' in request.data:
        config.show_target = request.data.get('show_target', True)

    config.is_joined = True
    config.joined_at = timezone.now()
    config.total_score = calculate_user_score(request.user)
    config.save()

    # 更新排名
    update_all_ranks()

    return Response(MyLeaderboardConfigSerializer(config).data)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def leave_leaderboard(request):
    """
    DELETE /leaderboard/leave/
    退出榜单
    """
    try:
        config = LeaderboardConfig.objects.get(user=request.user)
    except LeaderboardConfig.DoesNotExist:
        return Response({'error': '你还没有参与榜单'}, status=status.HTTP_400_BAD_REQUEST)

    if not config.is_joined:
        return Response({'error': '你还没有参与榜单'}, status=status.HTTP_400_BAD_REQUEST)

    config.is_joined = False
    config.rank = 0
    config.save()

    # 更新排名
    update_all_ranks()

    return Response({'message': '已退出榜单', 'is_joined': False})


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_config(request):
    """
    PATCH /leaderboard/config/
    更新榜单配置
    """
    serializer = UpdateConfigSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    try:
        config = LeaderboardConfig.objects.get(user=request.user)
    except LeaderboardConfig.DoesNotExist:
        return Response({'error': '你还没有参与榜单'}, status=status.HTTP_400_BAD_REQUEST)

    if not config.is_joined:
        return Response({'error': '你还没有参与榜单'}, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data

    # 检查化名修改限制
    if 'display_name' in data:
        if not config.can_change_name():
            days = config.days_until_name_change()
            return Response(
                {'error': f'化名修改需要7天后，当前还需{days}天'},
                status=status.HTTP_400_BAD_REQUEST
            )
        from django.utils import timezone
        config.display_name = data['display_name']
        config.name_changed_at = timezone.now()

    if 'show_avatar' in data:
        config.show_avatar = data['show_avatar']
    if 'show_school' in data:
        config.show_school = data['show_school']
    if 'show_target' in data:
        config.show_target = data['show_target']

    # 更新评分
    config.total_score = calculate_user_score(request.user)
    config.save()

    # 更新排名
    update_all_ranks()

    return Response(MyLeaderboardConfigSerializer(config).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def refresh_score(request):
    """
    POST /leaderboard/refresh/
    手动刷新我的评分（答题后调用）
    """
    try:
        config = LeaderboardConfig.objects.get(user=request.user)
    except LeaderboardConfig.DoesNotExist:
        return Response({'total_score': 0, 'rank': 0})

    if not config.is_joined:
        return Response({'total_score': 0, 'rank': 0})

    config.total_score = calculate_user_score(request.user)
    config.save()
    update_all_ranks()

    return Response({
        'total_score': config.total_score,
        'rank': config.rank,
    })


@api_view(['GET'])
@permission_classes([])  # 允许任何人查看
def user_detail(request, user_id):
    """
    GET /leaderboard/user/<user_id>/
    查看他人详情
    """
    try:
        config = LeaderboardConfig.objects.select_related('user').get(
            user_id=user_id,
            is_joined=True
        )
    except LeaderboardConfig.DoesNotExist:
        return Response({'error': '用户未上榜'}, status=status.HTTP_404_NOT_FOUND)

    return Response(LeaderboardUserSerializer(config).data)


# ============ URL 配置 ============
urlpatterns = [
    # 榜单列表
    ('GET', '/', leaderboard_list),
    # 我的配置
    ('GET', '/me/', my_config),
    # 参与榜单
    ('POST', '/join/', join_leaderboard),
    # 退出榜单
    ('DELETE', '/leave/', leave_leaderboard),
    # 更新配置
    ('PATCH', '/config/', update_config),
    # 刷新评分
    ('POST', '/refresh/', refresh_score),
    # 他人详情
    ('GET', '/user/<int:user_id>/', user_detail),
]

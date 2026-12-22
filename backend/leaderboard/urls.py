"""
Leaderboard URL 配置
"""
from django.urls import path
from . import views

app_name = 'leaderboard'

urlpatterns = [
    # 榜单列表
    path('', views.leaderboard_list, name='list'),

    # 我的配置
    path('me/', views.my_config, name='me'),

    # 参与/退出榜单
    path('join/', views.join_leaderboard, name='join'),
    path('leave/', views.leave_leaderboard, name='leave'),

    # 更新配置
    path('config/', views.update_config, name='config'),

    # 刷新评分
    path('refresh/', views.refresh_score, name='refresh'),

    # 他人详情
    path('user/<int:user_id>/', views.user_detail, name='user_detail'),
]

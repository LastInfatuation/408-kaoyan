"""
users/urls.py
"""
from django.urls import path
from . import views

urlpatterns = [
    # 微信小程序登录（保留）
    path('login/wechat/', views.wechat_login, name='wechat-login'),
    # 邮箱登录 / 注册
    path('send-code/', views.send_code, name='send-code'),
    path('register/email/', views.email_register, name='email-register'),
    path('login/email/', views.email_login, name='email-login'),
    # 个人资料
    path('profile/', views.user_profile, name='user-profile'),
    path('profile/avatar/', views.upload_avatar, name='upload-avatar'),
    # 密码
    path('reset-password/', views.reset_password, name='reset-password'),
    path('change-password/', views.change_password, name='change-password'),
]

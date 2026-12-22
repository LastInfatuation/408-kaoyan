"""
users/admin.py
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, UserVipOrder


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['id', 'nickname', 'openid_short', 'is_vip', 'vip_expire_at',
                    'total_questions_answered', 'created_at']
    list_filter = ['is_vip', 'is_active', 'date_joined']
    readonly_fields = ['openid', 'union_id', 'created_at', 'updated_at']
    search_fields = ['nickname', 'username', 'phone']

    fieldsets = UserAdmin.fieldsets + (
        ('微信信息', {'fields': ('openid', 'union_id', 'avatar_url', 'nickname', 'phone')}),
        ('VIP信息', {'fields': ('is_vip', 'vip_expire_at')}),
        ('统计', {'fields': ('total_questions_answered', 'correct_rate', 'streak_days', 'last_active_date')}),
    )

    def openid_short(self, obj):
        return obj.openid[:8] + '...' if obj.openid else '-'
    openid_short.short_description = 'OpenID'


@admin.register(UserVipOrder)
class UserVipOrderAdmin(admin.ModelAdmin):
    list_display = ['order_no', 'user', 'order_type', 'amount', 'status', 'created_at']
    list_filter = ['order_type', 'status']
    readonly_fields = ['order_no', 'created_at', 'paid_at']
    search_fields = ['order_no', 'user__nickname']

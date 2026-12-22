"""
Leaderboard 模型 - 用户刷题榜单配置
"""
from django.db import models
from django.conf import settings


class LeaderboardConfig(models.Model):
    """
    用户榜单配置表
    每个用户只有一条记录
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='leaderboard_config',
        verbose_name='用户'
    )

    # 参与状态
    is_joined = models.BooleanField(default=False, verbose_name='是否参与榜单')

    # 上榜信息
    display_name = models.CharField(
        max_length=20,
        blank=True, null=True,
        verbose_name='上榜化名'
    )
    name_changed_at = models.DateTimeField(
        null=True, blank=True,
        verbose_name='化名最后修改时间'
    )

    # 隐私控制
    show_avatar = models.BooleanField(default=True, verbose_name='显示头像')
    show_school = models.BooleanField(default=True, verbose_name='显示学校')
    show_target = models.BooleanField(default=True, verbose_name='显示目标分数')

    # 统计信息（冗余，加速查询）
    total_score = models.DecimalField(
        max_digits=8, decimal_places=2,
        default=0, verbose_name='综合评分'
    )
    rank = models.IntegerField(default=0, verbose_name='当前排名')

    # 时间戳
    joined_at = models.DateTimeField(null=True, blank=True, verbose_name='参与时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'leaderboard_config'
        verbose_name = '榜单配置'
        verbose_name_plural = '榜单配置'

    def __str__(self):
        return f'{self.user.username} - {self.display_name or "未上榜"}'

    def can_change_name(self):
        """检查化名是否可以修改（7天限制）"""
        if not self.name_changed_at:
            return True
        from django.utils import timezone
        from datetime import timedelta
        return timezone.now() >= self.name_changed_at + timedelta(days=7)

    def days_until_name_change(self):
        """距离下次可修改化名的天数（不足1天返回小数，精确到0.1）"""
        if not self.name_changed_at:
            return 0
        from django.utils import timezone
        from datetime import timedelta
        next_change = self.name_changed_at + timedelta(days=7)
        delta = next_change - timezone.now()
        if delta.total_seconds() <= 0:
            return 0
        # 返回天数，保留1位小数
        hours = delta.total_seconds() / 3600
        return round(hours / 24, 1)

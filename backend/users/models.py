"""
users/models.py - 用户模型
表名前缀: user_
"""
import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """
    扩展Django内置用户，支持微信登录 + 邮箱登录
    表名: user_accounts

    字段说明：
    - uid:     公开的唯一标识符，用于展示/分享（非Django内部字段）
    - username: Django内部唯一标识符，自动生成UUID，用户不可见
    - email:   允许重复（可为空）
    - nickname: 昵称，允许重复（用于显示）
    - openid:   微信OpenID，允许为空（绑定后唯一）
    """
    # ── 覆写父类字段，去掉 unique 约束（内部使用，不对用户暴露） ──────
    username = models.CharField(
        '内部用户名', max_length=150, unique=True, null=True, blank=True,
        help_text='Django内部使用，自动生成UUID，用户不可见'
    )
    email = models.EmailField(
        '邮箱地址', blank=True,
        help_text='允许为空，允许多人使用同一邮箱'
    )

    # ── 新增公开 UID（用于显示/分享） ────────────────────────────
    uid = models.CharField(
        '用户UID', max_length=16, unique=True, editable=False,
        help_text='公开的唯一标识符，用于展示和分享'
    )

    # ── 微信相关 ────────────────────────────────────────────────
    openid = models.CharField(
        '微信OpenID', max_length=64, unique=True, null=True, blank=True,
        help_text='绑定微信后填写，允许为空'
    )
    union_id = models.CharField(
        '微信UnionID', max_length=64, null=True, blank=True
    )
    avatar_url = models.CharField(
        '头像URL', max_length=500, null=True, blank=True, default=''
    )
    nickname = models.CharField(
        '昵称', max_length=50, null=True, blank=True,
        help_text='允许重复，用于显示'
    )
    phone = models.CharField(
        '手机号', max_length=20, null=True, blank=True
    )

    school = models.CharField(
        '学校', max_length=200, null=True, blank=True,
        help_text='学校，可为空'
    )
    target_score = models.IntegerField(
        '目标分数', null=True, blank=True,
        help_text='目标分数（考研总分），可为空'
    )

    # ── VIP ─────────────────────────────────────────────────────
    vip_expire_at = models.DateTimeField('VIP到期时间', null=True, blank=True)
    is_vip = models.BooleanField('是否VIP', default=False)

    # ── 统计 ────────────────────────────────────────────────────
    total_questions_answered = models.IntegerField('累计答题数', default=0)
    correct_rate = models.FloatField('总体正确率', default=0.0)
    streak_days = models.IntegerField('连续打卡天数', default=0)
    last_active_date = models.DateField('最后活跃日期', null=True, blank=True)
    deleted_wrong_count = models.IntegerField('删除错题数', default=0,
        help_text='刷题记录中已删除的错误记录数')
    total_study_seconds = models.IntegerField('累计刷题时长（秒）', default=0,
        help_text='用户累计刷题总时长，单位：秒')

    created_at = models.DateTimeField('注册时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'user_accounts'
        verbose_name = '用户'
        verbose_name_plural = '用户列表'

    def save(self, *args, **kwargs):
        # 注册时自动生成 uid 和 username
        if not self.uid:
            self.uid = uuid.uuid4().hex[:12].upper()  # 12位大写字母数字，如 A3F2B8C9D1E7
        if not self.username:
            self.username = uuid.uuid4().hex  # 32位UUID作为内部唯一标识
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nickname or f'用户{self.uid}'


class UserVipOrder(models.Model):
    """
    VIP订单记录
    表名: user_vip_orders
    """
    ORDER_TYPE_CHOICES = [
        ('monthly', '月度VIP'),
        ('yearly', '年度VIP'),
        ('gift', '赠送（新用户3个月）'),
    ]
    STATUS_CHOICES = [
        ('pending', '待支付'),
        ('paid', '已支付'),
        ('refunded', '已退款'),
        ('cancelled', '已取消'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE,
                              related_name='vip_orders', verbose_name='用户')
    order_no = models.CharField(max_length=64, unique=True, verbose_name='订单号')
    order_type = models.CharField(max_length=20, choices=ORDER_TYPE_CHOICES,
                                   verbose_name='订单类型')
    amount = models.DecimalField(max_digits=8, decimal_places=2, default=0,
                                  verbose_name='金额（元）')
    vip_days_granted = models.IntegerField(default=0, verbose_name='赠送VIP天数')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES,
                               default='pending', verbose_name='状态')
    wx_transaction_id = models.CharField(max_length=64, null=True, blank=True,
                                          verbose_name='微信支付交易号')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    paid_at = models.DateTimeField(null=True, blank=True, verbose_name='支付时间')

    class Meta:
        db_table = 'user_vip_orders'
        verbose_name = 'VIP订单'
        verbose_name_plural = 'VIP订单列表'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user} - {self.get_order_type_display()} - {self.amount}元'


class EmailCode(models.Model):
    """
    邮箱验证码记录
    表名: user_email_codes
    """
    email = models.EmailField(verbose_name='邮箱地址')
    code = models.CharField(max_length=6, verbose_name='验证码')
    purpose = models.CharField(max_length=20, choices=[
        ('register', '注册'),
        ('reset_password', '找回密码'),
        ('bind', '绑定邮箱'),
    ], verbose_name='用途')
    is_used = models.BooleanField(default=False, verbose_name='是否已使用')
    expire_at = models.DateTimeField(verbose_name='过期时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='发送时间')

    class Meta:
        db_table = 'user_email_codes'
        verbose_name = '邮箱验证码'
        verbose_name_plural = '邮箱验证码列表'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.email} - {self.purpose} - {"已用" if self.is_used else "未用"}'

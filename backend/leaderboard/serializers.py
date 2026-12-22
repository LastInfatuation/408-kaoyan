"""
Leaderboard 序列化器
"""
from rest_framework import serializers
from .models import LeaderboardConfig


class LeaderboardConfigSerializer(serializers.ModelSerializer):
    """榜单配置序列化器（查看他人时用）"""

    class Meta:
        model = LeaderboardConfig
        fields = [
            'display_name', 'show_avatar', 'show_school',
            'show_target', 'total_score', 'rank'
        ]


class LeaderboardUserSerializer(serializers.ModelSerializer):
    """
    榜单用户信息序列化器
    只显示上榜用户的基本信息和统计
    """
    username = serializers.CharField(source='user.username', read_only=True, allow_null=True)
    nickname = serializers.CharField(source='user.nickname', read_only=True, allow_null=True)
    avatar_url = serializers.SerializerMethodField()
    school = serializers.SerializerMethodField()
    target_score = serializers.SerializerMethodField()
    correct_rate = serializers.SerializerMethodField()
    total_questions = serializers.SerializerMethodField()
    total_time_minutes = serializers.SerializerMethodField()
    mastered_count = serializers.SerializerMethodField()
    distinct_count = serializers.SerializerMethodField()

    class Meta:
        model = LeaderboardConfig
        fields = [
            'username', 'nickname', 'avatar_url',
            'school', 'target_score',
            'display_name', 'show_avatar', 'show_school', 'show_target',
            'total_score', 'rank',
            'correct_rate', 'total_questions', 'total_time_minutes',
            'mastered_count', 'distinct_count',
        ]

    def get_avatar_url(self, obj):
        if not obj.show_avatar:
            return None
        try:
            return obj.user.avatar_url or None
        except Exception:
            return None

    def get_school(self, obj):
        if not obj.show_school:
            return None
        try:
            return obj.user.school or None
        except Exception:
            return None

    def get_target_score(self, obj):
        if not obj.show_target:
            return None
        try:
            return obj.user.target_score
        except Exception:
            return None

    def get_correct_rate(self, obj):
        """计算正确率"""
        from quiz.models import QuizRecord
        total = QuizRecord.objects.filter(user=obj.user).count()
        if total == 0:
            return 0
        correct = QuizRecord.objects.filter(user=obj.user, is_correct=True).count()
        return round(correct / total * 100, 1)

    def get_total_questions(self, obj):
        from quiz.models import QuizRecord
        return QuizRecord.objects.filter(user=obj.user).count()

    def get_total_time_minutes(self, obj):
        seconds = obj.user.total_study_seconds or 0
        return round(seconds / 60, 1)

    def get_mastered_count(self, obj):
        """获取已掌握的错题数"""
        from quiz.models import QuizMistake
        return QuizMistake.objects.filter(
            user=obj.user, is_mastered=True
        ).count()

    def get_distinct_count(self, obj):
        """获取去重刷题数"""
        from quiz.models import QuizRecord
        return QuizRecord.objects.filter(
            user=obj.user
        ).values('cs_question').distinct().count()


class MyLeaderboardConfigSerializer(serializers.ModelSerializer):
    """我的榜单配置（包含完整信息和操作限制）"""

    username = serializers.CharField(source='user.username', read_only=True)
    nickname = serializers.CharField(source='user.nickname', read_only=True, allow_null=True)
    avatar_url = serializers.CharField(source='user.avatar_url', read_only=True, allow_blank=True, allow_null=True)
    school = serializers.CharField(source='user.school', read_only=True, allow_blank=True, allow_null=True)
    target_score = serializers.IntegerField(source='user.target_score', read_only=True, allow_null=True)

    can_change_name = serializers.SerializerMethodField()
    days_until_name_change = serializers.SerializerMethodField()
    correct_rate = serializers.SerializerMethodField()
    total_questions = serializers.SerializerMethodField()
    total_time_minutes = serializers.SerializerMethodField()
    mastered_count = serializers.SerializerMethodField()
    distinct_count = serializers.SerializerMethodField()

    class Meta:
        model = LeaderboardConfig
        fields = [
            'username', 'nickname', 'avatar_url', 'school', 'target_score',
            'is_joined', 'display_name', 'name_changed_at',
            'show_avatar', 'show_school', 'show_target',
            'total_score', 'rank', 'joined_at',
            'can_change_name', 'days_until_name_change',
            'correct_rate', 'total_questions', 'total_time_minutes',
            'mastered_count', 'distinct_count',
        ]
        read_only_fields = [
            'username', 'nickname', 'avatar_url', 'school', 'target_score',
            'total_score', 'rank', 'joined_at', 'name_changed_at',
            'can_change_name', 'days_until_name_change',
            'correct_rate', 'total_questions', 'total_time_minutes',
            'mastered_count', 'distinct_count',
        ]

    def get_can_change_name(self, obj):
        return obj.can_change_name()

    def get_days_until_name_change(self, obj):
        return obj.days_until_name_change()

    def get_correct_rate(self, obj):
        user = obj.user
        from quiz.models import QuizRecord
        total = QuizRecord.objects.filter(user=user).count()
        if total == 0:
            return 0
        correct = QuizRecord.objects.filter(user=user, is_correct=True).count()
        return round(correct / total * 100, 1)

    def get_total_questions(self, obj):
        user = obj.user
        from quiz.models import QuizRecord
        return QuizRecord.objects.filter(user=user).count()

    def get_total_time_minutes(self, obj):
        seconds = obj.user.total_study_seconds or 0
        return round(seconds / 60, 1)

    def get_mastered_count(self, obj):
        from quiz.models import QuizMistake
        return QuizMistake.objects.filter(
            user=obj.user, is_mastered=True
        ).count()

    def get_distinct_count(self, obj):
        from quiz.models import QuizRecord
        return QuizRecord.objects.filter(
            user=obj.user
        ).values('cs_question').distinct().count()


class JoinLeaderboardSerializer(serializers.Serializer):
    """参与榜单"""
    display_name = serializers.CharField(min_length=2, max_length=20)
    show_avatar = serializers.BooleanField(default=True)
    show_school = serializers.BooleanField(default=True)
    show_target = serializers.BooleanField(default=True)


class UpdateConfigSerializer(serializers.Serializer):
    """更新配置"""
    display_name = serializers.CharField(min_length=2, max_length=20, required=False)
    show_avatar = serializers.BooleanField(required=False)
    show_school = serializers.BooleanField(required=False)
    show_target = serializers.BooleanField(required=False)

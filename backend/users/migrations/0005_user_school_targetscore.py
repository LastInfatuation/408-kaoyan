"""
0005_user_school_targetscore.py
用户表新增：school（学校）、target_score（目标分数）字段
"""
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0004_user_uid_add'),
    ]

    operations = [
        migrations.AddField(
            model_name='user',
            name='school',
            field=models.CharField(
                blank=True, help_text='学校，可为空', max_length=200,
                null=True, verbose_name='学校'
            ),
        ),
        migrations.AddField(
            model_name='user',
            name='target_score',
            field=models.IntegerField(
                blank=True, help_text='目标分数（考研总分），可为空',
                null=True, verbose_name='目标分数'
            ),
        ),
    ]

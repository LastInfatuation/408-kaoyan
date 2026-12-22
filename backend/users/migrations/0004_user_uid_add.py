# Generated migration: add uid field with default value

from django.db import migrations, models
import uuid


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0003_add_email_code'),
    ]

    operations = [
        # 添加 uid 字段，临时默认值为 1
        migrations.AddField(
            model_name='user',
            name='uid',
            field=models.CharField(
                default='1',
                editable=False,
                help_text='公开的唯一标识符，用于展示和分享',
                max_length=16,
                unique=True,
                verbose_name='用户UID'
            ),
        ),
        # 更新 username 字段允许 null
        migrations.AlterField(
            model_name='user',
            name='username',
            field=models.CharField(
                blank=True,
                help_text='Django内部使用，自动生成UUID，用户不可见',
                max_length=150,
                null=True,
                unique=True,
                verbose_name='内部用户名'
            ),
        ),
    ]

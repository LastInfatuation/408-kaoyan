"""
数据迁移：为已有题目分配 display_number（按现有id顺序编号）
"""
from django.db import migrations


def backfill_display_numbers(apps, schema_editor):
    CsQuestion = apps.get_model('cs_questions', 'CsQuestion')
    # 按创建顺序（id）给每道题分配序号
    for idx, q in enumerate(CsQuestion.objects.order_by('id').all(), start=1):
        q.display_number = idx
        q.save(update_fields=['display_number'])


def reverse_func(apps, schema_editor):
    pass  # 无需回滚


class Migration(migrations.Migration):
    dependencies = [
        ('cs_questions', '0003_csquestion_display_number'),
    ]

    operations = [
        migrations.RunPython(backfill_display_numbers, reverse_func),
    ]

"""
初始化408四科基础数据的脚本
运行: python manage.py shell < init_data.py
或者: python init_data.py (在项目根目录)
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kaoyan_backend.settings')
django.setup()

from cs_questions.models import CsSubject, CsChapter

# ──────────────────────────────────────────────
# 初始化408四科
# ──────────────────────────────────────────────
subjects_data = [
    {
        'code': 'ds',
        'name': '数据结构',
        'description': '考研408必考科目，包含线性表、树、图、排序、查找等核心内容',
        'icon': 'ds',
        'sort_order': 1,
        'chapters': [
            '绪论',
            '线性表',
            '栈、队列和数组',
            '串',
            '树与二叉树',
            '图',
            '查找',
            '排序',
        ]
    },
    {
        'code': 'co',
        'name': '计算机组成原理',
        'description': '考研408必考科目，包含数据表示、运算器、存储器、指令系统、总线、I/O等',
        'icon': 'co',
        'sort_order': 2,
        'chapters': [
            '计算机系统概述',
            '数据的表示和运算',
            '存储系统',
            '指令系统',
            '中央处理器（CPU）',
            '总线',
            '输入/输出系统（I/O）',
        ]
    },
    {
        'code': 'os',
        'name': '操作系统',
        'description': '考研408必考科目，包含进程管理、内存管理、文件系统、I/O管理等',
        'icon': 'os',
        'sort_order': 3,
        'chapters': [
            '操作系统概述',
            '进程管理',
            '内存管理',
            '文件管理',
            '输入/输出（I/O）管理',
        ]
    },
    {
        'code': 'cn',
        'name': '计算机网络',
        'description': '考研408必考科目，包含物理层、数据链路层、网络层、传输层、应用层等',
        'icon': 'cn',
        'sort_order': 4,
        'chapters': [
            '计算机网络体系结构',
            '物理层',
            '数据链路层',
            '网络层',
            '传输层',
            '应用层',
        ]
    },
]

print('开始初始化408四科数据...')

for s_data in subjects_data:
    chapters = s_data.pop('chapters')
    subject, created = CsSubject.objects.get_or_create(
        code=s_data['code'],
        defaults=s_data
    )
    action = '创建' if created else '已存在'
    print(f'  [{action}] 科目: {subject.name}')

    # 创建章节
    for i, chapter_name in enumerate(chapters, start=1):
        ch, ch_created = CsChapter.objects.get_or_create(
            subject=subject,
            chapter_no=i,
            defaults={
                'name': chapter_name,
                'sort_order': i,
                'is_active': True,
            }
        )
        if ch_created:
            print(f'    + 章节 {i}: {chapter_name}')

print('\n[OK] 初始化完成！')
print(f'  科目数: {CsSubject.objects.count()}')
print(f'  章节数: {CsChapter.objects.count()}')

"""
reset_database.py - 开发阶段数据库重置脚本
清空所有用户数据 + 重建表结构
"""
import os
import sys
import django

# 加载 Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kaoyan_backend.settings')
django.setup()

import pymysql
from django.conf import settings

def reset():
    # 连接 MySQL
    conn = pymysql.connect(
        host=settings.DATABASES['default']['HOST'],
        port=int(settings.DATABASES['default']['PORT']),
        user=settings.DATABASES['default']['USER'],
        password=settings.DATABASES['default']['PASSWORD'],
        charset='utf8mb4',
    )
    cursor = conn.cursor()
    db_name = settings.DATABASES['default']['NAME']

    print(f'Connecting to MySQL, target DB: {db_name}')

    # 切换到目标库
    cursor.execute(f'USE `{db_name}`')

    # 先删外键关联的表（按依赖顺序）
    tables_to_clear = [
        'user_vip_orders',   # -> user_accounts
        'authtoken_token',   # -> user_accounts
        'user_email_codes',  # 独立
        'user_accounts',     # 主表
    ]

    # 先查外键禁用约束
    cursor.execute('SET FOREIGN_KEY_CHECKS = 0')
    print('Disabled FK checks')

    for table in tables_to_clear:
        try:
            cursor.execute(f'TRUNCATE TABLE `{table}`')
            print(f'  OK: {table}')
        except Exception as e:
            print(f'  ERR: {table} -> {e}')

    cursor.execute('SET FOREIGN_KEY_CHECKS = 1')
    print('Re-enabled FK checks')

    conn.commit()
    cursor.close()
    conn.close()
    print()
    print('DONE. All user data cleared. Ready for migration.')

if __name__ == '__main__':
    reset()

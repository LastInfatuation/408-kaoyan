"""
seed_demo.py - 写入 10 道示例题（自编，仅用于演示刷题流程）

先执行 init_data.py 建好科目和章节，再运行本脚本：
    python seed_demo.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kaoyan_backend.settings')
django.setup()

from cs_questions.models import CsSubject, CsChapter, CsQuestion

DEMO_QUESTIONS = [
    # (科目, 章节号, 题干, 选项, 答案, 解析)
    ('ds', 2, '在长度为 n 的顺序表中删除第 i 个元素（1 ≤ i ≤ n），需要向后移动多少个元素？',
     {'A': 'n - i', 'B': 'n - i + 1', 'C': 'n - i - 1', 'D': 'i'},
     'A',
     '删除第 i 个元素后，原来第 i+1 到第 n 个元素依次前移一位，共移动 n - i 个元素。'),
    ('ds', 5, '一棵有 n 个结点的二叉树采用二叉链表存储，其中空指针域的个数是多少？',
     {'A': 'n - 1', 'B': 'n', 'C': 'n + 1', 'D': '2n'},
     'C',
     'n 个结点共有 2n 个指针域，其中 n - 1 个用于指向孩子结点，剩余 2n - (n - 1) = n + 1 个为空。'),
    ('ds', 7, '对长度为 n 的有序顺序表进行折半查找，其时间复杂度是多少？',
     {'A': 'O(1)', 'B': 'O(log n)', 'C': 'O(n)', 'D': 'O(n log n)'},
     'B',
     '折半查找每次将查找区间缩小一半，最多比较 ⌊log₂n⌋ + 1 次，时间复杂度为 O(log n)。'),
    ('co', 2, '8 位补码表示的带符号整数，其取值范围是多少？',
     {'A': '-128 ~ 127', 'B': '-127 ~ 128', 'C': '-127 ~ 127', 'D': '0 ~ 255'},
     'A',
     'n 位补码能表示 -2^(n-1) ~ 2^(n-1)-1，n = 8 时为 -128 ~ 127，其中 10000000 表示 -128，00000000 表示 0。'),
    ('co', 3, '在 Cache 与主存之间的数据交换中，一次调入或换出的单位是什么？',
     {'A': '字节', 'B': '字', 'C': '块（Cache 行）', 'D': '页'},
     'C',
     'Cache 与主存之间按块（Cache 行）为单位进行替换与传送，利用程序访问的局部性提高命中率。'),
    ('os', 2, '下列进程状态转换中，不可能直接发生的是哪一个？',
     {'A': '就绪态 → 运行态', 'B': '运行态 → 就绪态', 'C': '运行态 → 阻塞态', 'D': '阻塞态 → 运行态'},
     'D',
     '阻塞态必须等待所请求的事件完成后先转为就绪态，再由调度程序选中才能进入运行态，不能直接转换。'),
    ('os', 3, '在请求分页存储管理中，缺页中断属于哪一类中断？',
     {'A': '外部中断', 'B': '内部异常（故障）', 'C': '系统调用', 'D': '访管中断'},
     'B',
     '缺页中断由 CPU 执行访存指令时发现页面不在内存而引发，属于内部异常中的故障（fault），处理完成后可重新执行被中断的指令。'),
    ('cn', 3, '在 CSMA/CD 以太网中，争用期（冲突窗口）的长度等于多少？',
     {'A': 'τ', 'B': '2τ', 'C': '4τ', 'D': '8τ'},
     'B',
     'τ 为总线端到端的单程传播时延，争用期取 2τ：发送站在发送完毕后 2τ 时间内若未检测到冲突，即可确认本次发送没有发生冲突。'),
    ('cn', 4, '下列协议中，工作在网络层的是哪一个？',
     {'A': 'TCP', 'B': 'IP', 'C': 'HTTP', 'D': 'PPP'},
     'B',
     'IP 是网络层的核心协议；TCP 在传输层，HTTP 在应用层，PPP 是数据链路层协议。'),
    ('cn', 5, 'TCP 建立连接的三次握手中，第二次报文段携带的标志位是哪一组？',
     {'A': 'SYN', 'B': 'ACK', 'C': 'SYN + ACK', 'D': 'FIN + ACK'},
     'C',
     '第一次客户端发送 SYN，第二次服务器回复 SYN + ACK，第三次客户端再发送 ACK，连接建立完成。'),
]


def main():
    created = 0
    for code, chapter_no, content, options, answer, explanation in DEMO_QUESTIONS:
        subject = CsSubject.objects.filter(code=code).first()
        if not subject:
            print(f'[SKIP] 科目 {code} 不存在，请先运行 init_data.py')
            continue
        chapter = CsChapter.objects.filter(subject=subject, chapter_no=chapter_no).first()
        _, is_new = CsQuestion.objects.get_or_create(
            subject=subject,
            content=content,
            defaults={
                'chapter': chapter,
                'question_type': 'single',
                'difficulty': 1,
                'source_type': 'simulation',
                'options': options,
                'answer': answer,
                'answer_explanation': explanation,
                'is_published': True,
                'is_free': True,
                'review_status': 'approved',
            },
        )
        if is_new:
            created += 1
            print(f'  + [{code.upper()}] {content[:24]}...')

    print(f'\n[OK] 新增 {created} 道示例题，题库现有 {CsQuestion.objects.count()} 道题')


if __name__ == '__main__':
    main()

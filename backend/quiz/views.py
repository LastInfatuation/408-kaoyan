"""
quiz/views.py - 答题核心业务视图
"""
import logging
from django.utils import timezone
from django.db import transaction
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import QuizRecord, QuizMistake, QuizFavorite, QuizDailyStats, QuestionNote
from .serializers import (
    SubmitAnswerSerializer, QuizRecordSerializer,
    QuizMistakeSerializer, QuizFavoriteSerializer, QuizDailyStatsSerializer,
    QuestionNoteSerializer,
)
from cs_questions.models import CsQuestion

logger = logging.getLogger('kaoyan')


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_answer(request):
    """
    POST /api/quiz/submit/
    提交答案，记录答题结果，更新错题本

    这里用数据库事务保证数据一致性（防止并发问题）
    """
    serializer = SubmitAnswerSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data
    user = request.user

    try:
        question = CsQuestion.objects.get(pk=data['cs_question_id'], is_published=True)
    except CsQuestion.DoesNotExist:
        return Response({'error': '题目不存在'}, status=404)

    # 判断答题结果（后端独立验证，不信任前端传来的 is_correct）
    user_answer = data['user_answer'].strip().upper()
    correct_answer = question.answer.strip().upper()
    is_correct = user_answer == correct_answer

    with transaction.atomic():
        # 1. 记录答题记录
        record = QuizRecord.objects.create(
            user=user,
            cs_question=question,
            user_answer=data['user_answer'],
            is_correct=is_correct,
            time_spent=data.get('time_spent', 0),
            practice_mode=data.get('practice_mode', 'free'),
            question_set_id=data.get('question_set_id'),
        )

        # 2. 更新错题本
        if not is_correct:
            mistake, created = QuizMistake.objects.get_or_create(
                user=user,
                cs_question=question,
                defaults={'wrong_count': 1}
            )
            if not created:
                mistake.wrong_count += 1
                mistake.is_mastered = False
                mistake.mastered_at = None
                mistake.save(update_fields=['wrong_count', 'is_mastered', 'mastered_at'])
        else:
            # 答对了，检查是否在错题本里，如果是则标记为已掌握
            QuizMistake.objects.filter(
                user=user, cs_question=question, is_mastered=False
            ).update(is_mastered=True, mastered_at=timezone.now())

        # 3. 更新今日统计
        today = timezone.now().date()
        daily_stats, _ = QuizDailyStats.objects.get_or_create(
            user=user, date=today,
            defaults={'total_answered': 0, 'correct_count': 0}
        )
        daily_stats.total_answered += 1
        if is_correct:
            daily_stats.correct_count += 1
        daily_stats.time_spent_minutes += max(1, data.get('time_spent', 0) // 60)
        # 更新各科统计
        subject_code = question.subject.code
        breakdown = daily_stats.subject_breakdown or {}
        breakdown[subject_code] = breakdown.get(subject_code, 0) + 1
        daily_stats.subject_breakdown = breakdown
        daily_stats.save(update_fields=[
            'total_answered', 'correct_count', 'time_spent_minutes', 'subject_breakdown'
        ])

        # 4. 更新用户总计（简单累加，正确率异步计算）
        user.total_questions_answered += 1
        user.last_active_date = today
        # 累加刷题时长
        time_spent = data.get('time_spent', 0) or 0
        if time_spent > 0:
            user.total_study_seconds = (user.total_study_seconds or 0) + time_spent
        user.save(update_fields=['total_questions_answered', 'last_active_date', 'total_study_seconds'])

    return Response({
        'is_correct': is_correct,
        'correct_answer': correct_answer,
        'record_id': record.id,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mistake_list(request):
    """
    GET /api/quiz/mistakes/?mastered=false&subject=ds&page=1
    获取错题本列表
    """
    from django.db.models import Prefetch

    qs = QuizMistake.objects.filter(user=request.user).select_related(
        'cs_question', 'cs_question__subject', 'cs_question__chapter'
    ).prefetch_related(
        Prefetch(
            'cs_question__quiz_records',
            queryset=QuizRecord.objects.filter(user=request.user, is_correct=False).order_by('-created_at'),
            to_attr='_prefetched_user_records'
        )
    )

    # 科目筛选
    subject_code = request.query_params.get('subject')
    if subject_code:
        qs = qs.filter(cs_question__subject__code=subject_code)

    # 掌握状态筛选
    is_mastered = request.query_params.get('is_mastered')
    if is_mastered is not None:
        qs = qs.filter(is_mastered=is_mastered.lower() == 'true')

    # 关键词搜索
    keyword = request.query_params.get('keyword', '').strip()
    if keyword:
        qs = qs.filter(cs_question__content__icontains=keyword)

    # 排序
    ordering = request.query_params.get('ordering', 'display_number')
    if ordering == 'display_number':
        qs = qs.order_by('cs_question__display_number', 'cs_question__id')
    elif ordering == 'created_at':
        qs = qs.order_by('-created_at')
    elif ordering == 'difficulty':
        qs = qs.order_by('cs_question__difficulty', 'cs_question__id')
    else:
        qs = qs.order_by('cs_question__display_number', 'cs_question__id')

    # 分页（可选 10/20/50，默认 20）
    _page_size = int(request.query_params.get('page_size', 20))
    page_size = _page_size if _page_size in (10, 20, 50) else 20
    page = int(request.query_params.get('page', 1))
    offset = (page - 1) * page_size
    total = qs.count()

    return Response({
        'total': total,
        'page': page,
        'page_size': page_size,
        'results': QuizMistakeSerializer(qs[offset:offset + page_size], many=True).data,
    })


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_mistake(request, pk):
    """
    PATCH /api/quiz/mistakes/<pk>/
    更新错题状态（标记掌握、添加笔记）
    """
    try:
        mistake = QuizMistake.objects.get(pk=pk, user=request.user)
    except QuizMistake.DoesNotExist:
        return Response({'error': '错题不存在'}, status=404)

    if 'is_mastered' in request.data:
        mistake.is_mastered = request.data['is_mastered']
        if mistake.is_mastered:
            mistake.mastered_at = timezone.now()
    if 'user_note' in request.data:
        mistake.user_note = request.data['user_note']

    mistake.save()
    return Response(QuizMistakeSerializer(mistake).data)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_mistake(request, pk):
    """
    DELETE /api/quiz/mistakes/<pk>/delete/
    删除单条错题，同时删除该题所有答错记录
    返回删除的刷题记录数量
    """
    try:
        mistake = QuizMistake.objects.get(pk=pk, user=request.user)
    except QuizMistake.DoesNotExist:
        return Response({'error': '错题不存在'}, status=status.HTTP_404_NOT_FOUND)

    question_id = mistake.cs_question_id

    # 删除该题所有答错的刷题记录
    deleted_count, _ = QuizRecord.objects.filter(
        user=request.user,
        cs_question_id=question_id,
        is_correct=False
    ).delete()

    mistake.delete()

    # 累加到用户的删除错题计数
    request.user.deleted_wrong_count += deleted_count
    request.user.save(update_fields=['deleted_wrong_count'])

    return Response({
        'message': '错题已删除',
        'deleted_records': deleted_count,
    })


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def clear_mistakes(request):
    """
    DELETE /api/quiz/mistakes/clear/
    清空用户所有错题本，同时删除所有错题记录的刷题记录
    返回删除的刷题记录数量
    """
    mistakes = QuizMistake.objects.filter(user=request.user)
    question_ids = list(mistakes.values_list('cs_question_id', flat=True))

    deleted_count, _ = QuizRecord.objects.filter(
        user=request.user,
        cs_question_id__in=question_ids,
        is_correct=False
    ).delete()

    mistakes.delete()

    # 累加到用户的删除错题计数
    request.user.deleted_wrong_count += deleted_count
    request.user.save(update_fields=['deleted_wrong_count'])

    return Response({
        'message': '错题本已清空',
        'deleted_records': deleted_count,
    })


@api_view(['GET', 'POST', 'DELETE'])
@permission_classes([IsAuthenticated])
def favorite(request, question_id=None):
    """
    GET    /api/quiz/favorites/            - 获取收藏列表
    POST   /api/quiz/favorites/<id>/       - 收藏题目
    DELETE /api/quiz/favorites/<id>/       - 取消收藏
    """
    if request.method == 'GET':
        favs = QuizFavorite.objects.filter(user=request.user).select_related(
            'cs_question', 'cs_question__subject'
        )
        # 科目筛选
        subject_code = request.query_params.get('subject')
        if subject_code:
            favs = favs.filter(cs_question__subject__code=subject_code)

        # 关键词搜索
        keyword = request.query_params.get('keyword', '').strip()
        if keyword:
            favs = favs.filter(cs_question__content__icontains=keyword)

        # 排序
        ordering = request.query_params.get('ordering', 'display_number')
        if ordering == 'display_number':
            favs = favs.order_by('cs_question__display_number', 'cs_question__id')
        elif ordering == 'created_at':
            favs = favs.order_by('-created_at')
        else:
            favs = favs.order_by('cs_question__display_number', 'cs_question__id')

        # 分页（可选 10/20/50，默认 20）
        _page_size = int(request.query_params.get('page_size', 20))
        page_size = _page_size if _page_size in (10, 20, 50) else 20
        page = int(request.query_params.get('page', 1))
        offset = (page - 1) * page_size
        total = favs.count()

        return Response({
            'total': total,
            'page': page,
            'page_size': page_size,
            'results': QuizFavoriteSerializer(favs[offset:offset + page_size], many=True).data,
        })

    if request.method == 'POST':
        try:
            question = CsQuestion.objects.get(pk=question_id, is_published=True)
        except CsQuestion.DoesNotExist:
            return Response({'error': '题目不存在'}, status=404)

        fav, created = QuizFavorite.objects.get_or_create(
            user=request.user, cs_question=question,
            defaults={'user_note': request.data.get('user_note', '')}
        )
        return Response({'created': created, 'id': fav.id},
                        status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

    if request.method == 'DELETE':
        QuizFavorite.objects.filter(user=request.user, cs_question_id=question_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def clear_favorites(request):
    """
    DELETE /api/quiz/favorites/clear/
    清空用户所有收藏
    """
    deleted_count, _ = QuizFavorite.objects.filter(user=request.user).delete()
    return Response({
        'message': '收藏夹已清空',
        'deleted_count': deleted_count,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def daily_stats(request):
    """
    GET /api/quiz/daily-stats/?days=30
    获取最近N天的学习统计（用于打卡日历、趋势图）
    """
    days = min(int(request.query_params.get('days', 30)), 90)
    from datetime import date, timedelta
    start_date = date.today() - timedelta(days=days)

    stats = QuizDailyStats.objects.filter(
        user=request.user,
        date__gte=start_date
    ).order_by('date')

    return Response(QuizDailyStatsSerializer(stats, many=True).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def history_records(request):
    """
    GET /api/quiz/records/?page=1&page_size=20&ordering=created_at&subject=ds&is_correct=true
    获取用户全部刷题记录（历史），支持分页、排序、筛选
    注意：stats 始终基于全局数据，不受筛选条件影响
    """
    from cs_questions.models import CsQuestion

    # 分页（可选 10/20/50，默认 20）
    _page_size = int(request.query_params.get('page_size', 20))
    page_size = _page_size if _page_size in (10, 20, 50) else 20
    page = int(request.query_params.get('page', 1))
    offset = (page - 1) * page_size

    # 全局统计（不受任何筛选影响）
    global_qs = QuizRecord.objects.filter(
        user=request.user, cs_question__isnull=False
    )
    stats_total = global_qs.count()
    stats_correct = global_qs.filter(is_correct=True).count()
    stats_wrong = global_qs.filter(is_correct=False).count()
    stats_distinct = global_qs.values('cs_question').distinct().count()
    bank_total = CsQuestion.objects.filter(is_published=True).count()

    # 筛选后的查询集
    qs = QuizRecord.objects.filter(
        user=request.user, cs_question__isnull=False
    ).select_related(
        'cs_question', 'cs_question__subject'
    )

    # 科目筛选
    subject_code = request.query_params.get('subject')
    if subject_code:
        qs = qs.filter(cs_question__subject__code=subject_code)

    # 结果筛选
    is_correct = request.query_params.get('is_correct')
    if is_correct is not None:
        qs = qs.filter(is_correct=is_correct.lower() == 'true')

    # 关键词搜索
    keyword = request.query_params.get('keyword', '').strip()
    if keyword:
        qs = qs.filter(cs_question__content__icontains=keyword)

    # 排序（默认时间倒序）
    ordering = request.query_params.get('ordering', 'created_at')
    if ordering == 'created_at':
        qs = qs.order_by('-created_at')
    elif ordering == 'display_number':
        qs = qs.order_by('cs_question__display_number', 'cs_question__id')
    elif ordering == 'is_correct':
        qs = qs.order_by('is_correct', '-created_at')
    else:
        qs = qs.order_by('-created_at')

    total = qs.count()
    records = []
    for r in qs[offset:offset + page_size]:
        q = r.cs_question
        records.append({
            'id': r.id,
            'question_id': q.id,
            'display_number': q.display_number,
            'content': q.content,
            'question_type': q.get_question_type_display(),
            'subject_name': q.subject.name,
            'subject_code': q.subject.code,
            'difficulty': q.difficulty,
            'user_answer': r.user_answer,
            'correct_answer': q.answer,
            'is_correct': r.is_correct,
            'time_spent': r.time_spent,
            'practice_mode': r.practice_mode,
            'created_at': r.created_at,
        })

    return Response({
        'total': total,
        'page': page,
        'page_size': page_size,
        # 全局统计数据（不受筛选影响，始终显示用户整体情况）
        'stats_total': stats_total,
        'stats_correct': stats_correct,
        'stats_wrong': stats_wrong,
        'stats_distinct': stats_distinct,
        'bank_total': bank_total,
        'deleted_wrong_count': request.user.deleted_wrong_count,
        'total_study_seconds': request.user.total_study_seconds or 0,
        'results': records,
    })


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_record(request, pk):
    """
    DELETE /api/quiz/records/<pk>/delete/
    删除单条刷题记录，如果该题所有错题记录都删了则同步删除错题本记录
    """
    try:
        record = QuizRecord.objects.get(pk=pk, user=request.user)
    except QuizRecord.DoesNotExist:
        return Response({'error': '记录不存在'}, status=status.HTTP_404_NOT_FOUND)

    is_correct = record.is_correct
    question_id = record.cs_question_id
    record.delete()

    # 如果删的是错题记录，累加删除计数
    if not is_correct:
        request.user.deleted_wrong_count += 1
        request.user.save(update_fields=['deleted_wrong_count'])

    # 如果删的是错题记录，检查该题是否还有其他错题记录
    if not is_correct:
        remaining_wrong = QuizRecord.objects.filter(
            user=request.user,
            cs_question_id=question_id,
            is_correct=False
        ).count()
        if remaining_wrong == 0:
            QuizMistake.objects.filter(
                user=request.user,
                cs_question_id=question_id
            ).delete()
            return Response({
                'message': '记录已删除，错题本记录同步删除',
                'mistake_removed': True,
            })
        return Response({
            'message': '记录已删除',
            'mistake_removed': False,
        })

    return Response({'message': '记录已删除'})


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def clear_records(request):
    """
    DELETE /api/quiz/records/clear/
    清空用户所有刷题记录，同时清空错题本
    """
    # 统计错误记录数（用于累加到删除计数）
    wrong_count = QuizRecord.objects.filter(user=request.user, is_correct=False).count()

    QuizMistake.objects.filter(user=request.user).delete()
    deleted_count, _ = QuizRecord.objects.filter(user=request.user).delete()

    # 累加到用户的删除错题计数
    request.user.deleted_wrong_count += wrong_count
    request.user.save(update_fields=['deleted_wrong_count'])

    return Response({
        'message': '刷题记录已清空',
        'deleted_count': deleted_count,
    })


# ============ 笔记相关 ============

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def note_list(request):
    """
    GET  /api/notes/                  - 笔记列表（?type=question&page=1）
    POST /api/notes/                  - 创建笔记（type=question 关联题目，type=essay 随笔）
    """
    if request.method == 'POST':
        serializer = QuestionNoteSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        note_type = data.get('note_type', 'question')
        cs_question_id = data.get('cs_question_id')

        if note_type == 'question':
            # 题目笔记：upsert（同一用户同一题目只有一条）
            if not cs_question_id:
                return Response({'error': '题目笔记必须指定 cs_question_id'}, status=400)
            try:
                question = CsQuestion.objects.get(pk=cs_question_id, is_published=True)
            except CsQuestion.DoesNotExist:
                return Response({'error': '题目不存在'}, status=404)

            note, created = QuestionNote.objects.update_or_create(
                user=request.user,
                cs_question=question,
                note_type='question',
                defaults={
                    'content': data.get('content', ''),
                    'tags': data.get('tags', ''),
                }
            )
        else:
            # 随笔：允许无题目关联
            note = QuestionNote.objects.create(
                user=request.user,
                note_type='essay',
                cs_question_id=cs_question_id or None,
                title=data.get('title', '') or None,
                content=data.get('content', ''),
            )
            created = True

        return Response(
            QuestionNoteSerializer(note).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
        )

    # GET
    qs = QuestionNote.objects.filter(user=request.user).select_related(
        'cs_question', 'cs_question__subject'
    )

    note_type = request.query_params.get('type')
    if note_type:
        qs = qs.filter(note_type=note_type)

    # 题目笔记按科目筛选
    subject_code = request.query_params.get('subject')
    if subject_code:
        qs = qs.filter(cs_question__subject__code=subject_code)

    # 笔记本标签筛选（逗号分隔，支持模糊匹配）
    tag = request.query_params.get('tag', '').strip()
    if tag:
        qs = qs.filter(tags__icontains=tag)

    # 关键词搜索（搜内容或标题）
    keyword = request.query_params.get('keyword', '').strip()
    if keyword:
        from django.db.models import Q
        qs = qs.filter(
            Q(content__icontains=keyword) | Q(title__icontains=keyword)
        )

    # 排序（随笔置顶优先）
    note_type_for_order = request.query_params.get('type')
    if note_type_for_order == 'essay':
        qs = qs.order_by('-is_starred', '-updated_at')
    else:
        ordering = request.query_params.get('ordering', 'updated_at')
        if ordering == 'updated_at':
            qs = qs.order_by('-updated_at')
        elif ordering == 'created_at':
            qs = qs.order_by('-created_at')
        elif ordering == 'display_number':
            qs = qs.order_by('cs_question__display_number', 'cs_question__id')
        else:
            qs = qs.order_by('-updated_at')

    # 分页（10/20/50，默认 20）
    _page_size = int(request.query_params.get('page_size', 20))
    page_size = _page_size if _page_size in (10, 20, 50) else 20
    page = int(request.query_params.get('page', 1))
    offset = (page - 1) * page_size
    total = qs.count()

    return Response({
        'total': total,
        'page': page,
        'page_size': page_size,
        'results': QuestionNoteSerializer(qs[offset:offset + page_size], many=True).data,
    })


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def note_detail(request, pk):
    """
    GET    /api/notes/<pk>/      - 获取笔记详情
    PUT    /api/notes/<pk>/      - 更新笔记
    DELETE /api/notes/<pk>/      - 删除笔记
    """
    try:
        note = QuestionNote.objects.get(pk=pk, user=request.user)
    except QuestionNote.DoesNotExist:
        return Response({'error': '笔记不存在'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        return Response(QuestionNoteSerializer(note).data)

    if request.method in ('PUT', 'PATCH'):
        if 'content' in request.data:
            note.content = request.data['content']
        if 'title' in request.data:
            note.title = request.data['title']
        if 'tags' in request.data:
            note.tags = request.data['tags']
        if 'is_starred' in request.data:
            note.is_starred = request.data['is_starred']
        note.save()
        return Response(QuestionNoteSerializer(note).data)

    if request.method == 'DELETE':
        note.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET', 'POST', 'DELETE'])
@permission_classes([IsAuthenticated])
def question_note(request, question_id):
    """
    GET    /api/questions/<id>/note/  - 获取某题的笔记
    POST   /api/questions/<id>/note/  - 创建/更新某题的笔记（upsert）
    DELETE /api/questions/<id>/note/ - 删除某题的笔记
    """
    try:
        question = CsQuestion.objects.get(pk=question_id, is_published=True)
    except CsQuestion.DoesNotExist:
        return Response({'error': '题目不存在'}, status=404)

    if request.method == 'GET':
        note = QuestionNote.objects.filter(
            user=request.user, cs_question=question, note_type='question'
        ).first()
        if note:
            return Response(QuestionNoteSerializer(note).data)
        return Response({'id': None, 'content': '', 'cs_question_id': question_id})

    if request.method == 'POST':
        content = request.data.get('content', '')
        note, _ = QuestionNote.objects.update_or_create(
            user=request.user,
            cs_question=question,
            note_type='question',
            defaults={'content': content}
        )
        return Response(QuestionNoteSerializer(note).data, status=status.HTTP_201_CREATED)

    if request.method == 'DELETE':
        QuestionNote.objects.filter(
            user=request.user, cs_question=question, note_type='question'
        ).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

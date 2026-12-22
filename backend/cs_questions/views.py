"""
cs_questions/views.py - 题库相关API视图
"""
import logging
from django.core.cache import cache
from rest_framework import generics, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from .models import CsSubject, CsChapter, CsQuestion, CsQuestionSet
from .serializers import (
    CsSubjectSerializer, CsChapterSerializer,
    CsQuestionListSerializer, CsQuestionDetailSerializer,
    CsQuestionSetSerializer,
)

logger = logging.getLogger('kaoyan')


@api_view(['GET'])
@permission_classes([AllowAny])
def subject_list(request):
    """
    GET /api/cs/subjects/
    获取408四科列表（无需登录，数据缓存1小时）
    """
    cache_key = 'cs_subjects_list'
    data = cache.get(cache_key)
    if not data:
        subjects = CsSubject.objects.filter(is_active=True).order_by('sort_order')
        data = CsSubjectSerializer(subjects, many=True).data
        cache.set(cache_key, data, 3600)
    return Response(data)


@api_view(['GET'])
@permission_classes([AllowAny])
def chapter_list(request, subject_code):
    """
    GET /api/cs/subjects/<subject_code>/chapters/
    获取某科目的章节列表
    """
    cache_key = f'cs_chapters_{subject_code}'
    data = cache.get(cache_key)
    if not data:
        chapters = CsChapter.objects.filter(
            subject__code=subject_code, is_active=True
        ).order_by('sort_order')
        data = CsChapterSerializer(chapters, many=True).data
        cache.set(cache_key, data, 3600)
    return Response(data)


@api_view(['GET'])
@permission_classes([AllowAny])
def question_list(request):
    """
    GET /api/cs/questions/?subject=ds&chapter=1&difficulty=2&page=1
    获取题目列表（不含答案）
    支持筛选: subject(科目code)、chapter(章节id)、difficulty(难度)、type(题型)
    """
    qs = CsQuestion.objects.filter(is_published=True).select_related('subject', 'chapter')

    # 筛选
    subject_code = request.query_params.get('subject')
    chapter_id = request.query_params.get('chapter')
    difficulty = request.query_params.get('difficulty')
    question_type = request.query_params.get('type')
    source_type = request.query_params.get('source')
    source_year = request.query_params.get('year')
    keyword = request.query_params.get('keyword', '').strip()

    if subject_code:
        qs = qs.filter(subject__code=subject_code)
    if chapter_id:
        qs = qs.filter(chapter_id=chapter_id)
    if difficulty:
        qs = qs.filter(difficulty=difficulty)
    if question_type:
        qs = qs.filter(question_type=question_type)
    if source_type:
        qs = qs.filter(source_type=source_type)
    if source_year:
        qs = qs.filter(source_year=source_year)
    if keyword:
        qs = qs.filter(content__icontains=keyword)

    # 排序（默认按题目序号）
    ordering = request.query_params.get('ordering', 'display_number')
    if ordering == 'display_number':
        qs = qs.order_by('display_number', 'id')
    elif ordering == 'created_at':
        qs = qs.order_by('-created_at')
    elif ordering == 'difficulty':
        qs = qs.order_by('difficulty', 'id')
    elif ordering == 'subject':
        qs = qs.order_by('subject__sort_order', 'id')

    # 分页（可选 10/20/50，默认 20）
    _page_size = int(request.query_params.get('page_size', 20))
    page_size = _page_size if _page_size in (10, 20, 50) else 20
    page = int(request.query_params.get('page', 1))
    offset = (page - 1) * page_size
    total = qs.count()
    questions = qs[offset: offset + page_size]

    return Response({
        'total': total,
        'page': page,
        'page_size': page_size,
        'results': CsQuestionListSerializer(questions, many=True).data,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def question_detail(request, pk):
    """
    GET /api/cs/questions/<pk>/answer/
    获取题目答案详情（用户提交答案后才能查看）
    注意：答案信息不在列表接口里，只在这里
    """
    try:
        question = CsQuestion.objects.select_related('subject', 'chapter').get(
            pk=pk, is_published=True
        )
    except CsQuestion.DoesNotExist:
        return Response({'error': '题目不存在'}, status=404)

    # 付费题目检查
    if not question.is_free and not request.user.is_vip:
        return Response({'error': '该题目需要VIP权限'}, status=403)

    return Response(CsQuestionDetailSerializer(question).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def question_set_list(request):
    """
    GET /api/cs/question-sets/?subject=ds&type=real_exam
    获取题集列表（历年真题卷、章节练习等）
    """
    qs = CsQuestionSet.objects.filter(is_published=True)
    subject_code = request.query_params.get('subject')
    set_type = request.query_params.get('type')
    if subject_code:
        qs = qs.filter(subject__code=subject_code)
    if set_type:
        qs = qs.filter(set_type=set_type)

    return Response(CsQuestionSetSerializer(qs.order_by('sort_order'), many=True).data)

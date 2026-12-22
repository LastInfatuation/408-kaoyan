"""
cs_questions/urls.py
"""
from django.urls import path
from . import views

urlpatterns = [
    path('subjects/', views.subject_list, name='subject-list'),
    path('subjects/<str:subject_code>/chapters/', views.chapter_list, name='chapter-list'),
    path('questions/', views.question_list, name='question-list'),
    path('questions/<int:pk>/answer/', views.question_detail, name='question-detail'),
    path('question-sets/', views.question_set_list, name='question-set-list'),
]

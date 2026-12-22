"""
quiz/urls.py
"""
from django.urls import path
from . import views

urlpatterns = [
    path('submit/', views.submit_answer, name='submit-answer'),
    path('mistakes/', views.mistake_list, name='mistake-list'),
    path('mistakes/<int:pk>/', views.update_mistake, name='update-mistake'),
    path('mistakes/<int:pk>/delete/', views.delete_mistake, name='delete-mistake'),
    path('mistakes/clear/', views.clear_mistakes, name='clear-mistakes'),
    path('favorites/', views.favorite, name='favorite-list'),
    path('favorites/<int:question_id>/', views.favorite, name='favorite-detail'),
    path('favorites/clear/', views.clear_favorites, name='clear-favorites'),
    path('records/', views.history_records, name='history-records'),
    path('records/<int:pk>/delete/', views.delete_record, name='delete-record'),
    path('records/clear/', views.clear_records, name='clear-records'),
    path('daily-stats/', views.daily_stats, name='daily-stats'),
    # 笔记
    path('notes/', views.note_list, name='note-list'),
    path('notes/<int:pk>/', views.note_detail, name='note-detail'),
    path('questions/<int:question_id>/note/', views.question_note, name='question-note'),
]

from django.urls import path

from . import views

app_name = 'attendance'

urlpatterns = [
    path('teaching/offerings/<int:offering_pk>/sessions/', views.SessionListView.as_view(), name='session_list'),
    path('teaching/offerings/<int:offering_pk>/sessions/new/', views.SessionCreateView.as_view(), name='session_create'),
    path('teaching/sessions/<int:pk>/', views.SessionMarkView.as_view(), name='session_mark'),
    path('teaching/sessions/<int:pk>/edit/', views.SessionUpdateView.as_view(), name='session_update'),
    path('teaching/sessions/<int:pk>/delete/', views.SessionDeleteView.as_view(), name='session_delete'),
    path('study/attendance/', views.StudentAttendanceView.as_view(), name='student_summary'),
    path('study/attendance/<int:offering_pk>/', views.StudentAttendanceDetailView.as_view(), name='student_detail'),
    path('manage/attendance/', views.AttendanceReviewView.as_view(), name='review'),
]

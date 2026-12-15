from django.urls import path

from . import views

app_name = 'grades'

urlpatterns = [
    path('teaching/offerings/<int:offering_pk>/grades/', views.GradebookView.as_view(), name='gradebook'),
    path('teaching/offerings/<int:offering_pk>/assessments/new/', views.AssessmentCreateView.as_view(), name='assessment_create'),
    path('teaching/assessments/<int:pk>/edit/', views.AssessmentUpdateView.as_view(), name='assessment_update'),
    path('teaching/assessments/<int:pk>/delete/', views.AssessmentDeleteView.as_view(), name='assessment_delete'),
    path('teaching/assessments/<int:pk>/grades/', views.GradeEntryView.as_view(), name='grade_entry'),
    path('study/grades/', views.StudentResultsView.as_view(), name='student_results'),
    path('manage/grades/', views.AdminOfferingListView.as_view(), name='offering_list'),
    path('manage/offerings/<int:offering_pk>/grades/', views.AdminGradebookView.as_view(), name='admin_gradebook'),
]

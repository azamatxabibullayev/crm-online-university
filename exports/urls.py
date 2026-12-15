from django.urls import path

from . import views

app_name = 'exports'

urlpatterns = [
    path('export/offerings/<int:offering_pk>/students.csv', views.StudentsExportView.as_view(), name='students'),
    path('export/offerings/<int:offering_pk>/attendance.csv', views.AttendanceExportView.as_view(), name='attendance'),
    path('export/offerings/<int:offering_pk>/gradebook.csv', views.GradebookExportView.as_view(), name='gradebook'),
]

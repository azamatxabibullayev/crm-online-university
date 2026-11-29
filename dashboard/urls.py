from django.urls import path

from . import views

app_name = 'dashboard'

urlpatterns = [
    path('dashboard/', views.HomeRedirectView.as_view(), name='home'),
    path('dashboard/admin/', views.AdminDashboardView.as_view(), name='admin'),
    path('dashboard/instructor/', views.InstructorDashboardView.as_view(), name='instructor'),
    path('dashboard/student/', views.StudentDashboardView.as_view(), name='student'),
]

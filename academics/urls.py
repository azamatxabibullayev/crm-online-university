from django.urls import path

from . import views

app_name = 'academics'

urlpatterns = [
    path('manage/programs/', views.ProgramListView.as_view(), name='program_list'),
    path('manage/programs/new/', views.ProgramCreateView.as_view(), name='program_create'),
    path('manage/programs/<int:pk>/edit/', views.ProgramUpdateView.as_view(), name='program_update'),
    path('manage/programs/<int:pk>/delete/', views.ProgramDeleteView.as_view(), name='program_delete'),

    path('manage/courses/', views.CourseListView.as_view(), name='course_list'),
    path('manage/courses/new/', views.CourseCreateView.as_view(), name='course_create'),
    path('manage/courses/<int:pk>/edit/', views.CourseUpdateView.as_view(), name='course_update'),
    path('manage/courses/<int:pk>/delete/', views.CourseDeleteView.as_view(), name='course_delete'),

    path('manage/terms/', views.TermListView.as_view(), name='term_list'),
    path('manage/terms/new/', views.TermCreateView.as_view(), name='term_create'),
    path('manage/terms/<int:pk>/edit/', views.TermUpdateView.as_view(), name='term_update'),
    path('manage/terms/<int:pk>/delete/', views.TermDeleteView.as_view(), name='term_delete'),

    path('manage/offerings/', views.OfferingListView.as_view(), name='offering_list'),
    path('manage/offerings/new/', views.OfferingCreateView.as_view(), name='offering_create'),
    path('manage/offerings/<int:pk>/', views.OfferingDetailView.as_view(), name='offering_detail'),
    path('manage/offerings/<int:pk>/edit/', views.OfferingUpdateView.as_view(), name='offering_update'),
    path('manage/offerings/<int:pk>/delete/', views.OfferingDeleteView.as_view(), name='offering_delete'),
    path('manage/offerings/<int:pk>/enroll/', views.OfferingEnrollView.as_view(), name='offering_enroll'),
    path(
        'manage/offerings/<int:offering_pk>/enrollments/<int:pk>/remove/',
        views.EnrollmentRemoveView.as_view(),
        name='enrollment_remove',
    ),

    path('manage/instructors/', views.InstructorListView.as_view(), name='instructor_list'),
    path('manage/instructors/new/', views.InstructorCreateView.as_view(), name='instructor_create'),
    path('manage/instructors/<int:pk>/edit/', views.InstructorUpdateView.as_view(), name='instructor_update'),
    path('manage/instructors/<int:pk>/delete/', views.InstructorDeleteView.as_view(), name='instructor_delete'),
    path('manage/instructors/<int:pk>/resend/', views.InstructorResendSetupLinkView.as_view(), name='instructor_resend'),

    path('manage/students/', views.StudentListView.as_view(), name='student_list'),
    path('manage/students/new/', views.StudentCreateView.as_view(), name='student_create'),
    path('manage/students/<int:pk>/edit/', views.StudentUpdateView.as_view(), name='student_update'),
    path('manage/students/<int:pk>/delete/', views.StudentDeleteView.as_view(), name='student_delete'),
    path('manage/students/<int:pk>/resend/', views.StudentResendSetupLinkView.as_view(), name='student_resend'),

    path('teaching/offerings/', views.TeachingOfferingListView.as_view(), name='teaching_offerings'),
    path('teaching/offerings/<int:pk>/', views.TeachingOfferingDetailView.as_view(), name='teaching_offering'),

    path('study/courses/', views.MyCoursesView.as_view(), name='my_courses'),
]

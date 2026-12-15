from django.contrib import admin

from .models import StudentRequest


@admin.register(StudentRequest)
class StudentRequestAdmin(admin.ModelAdmin):
    list_display = ('subject', 'student', 'kind', 'status', 'created_at')
    list_filter = ('kind', 'status')
    search_fields = ('subject', 'student__user__last_name', 'student__student_number')

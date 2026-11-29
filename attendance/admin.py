from django.contrib import admin

from .models import AttendanceRecord, ClassSession

admin.site.register(ClassSession)
admin.site.register(AttendanceRecord)

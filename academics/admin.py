from django.contrib import admin

from .models import Course, CourseOffering, Enrollment, InstructorProfile, Program, StudentProfile, Term

admin.site.register(Program)
admin.site.register(Course)
admin.site.register(Term)
admin.site.register(CourseOffering)
admin.site.register(InstructorProfile)
admin.site.register(StudentProfile)
admin.site.register(Enrollment)

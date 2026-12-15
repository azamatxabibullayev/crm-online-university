from django.contrib import admin

from .models import ScheduleSlot


@admin.register(ScheduleSlot)
class ScheduleSlotAdmin(admin.ModelAdmin):
    list_display = ('offering', 'weekday', 'start_time', 'end_time', 'room')
    list_filter = ('weekday',)
    search_fields = ('room', 'offering__course__code')

from django import forms

from academics.models import CourseOffering
from core.widgets import TimeInput

from .models import ScheduleSlot


class SlotForm(forms.ModelForm):
    class Meta:
        model = ScheduleSlot
        fields = ['offering', 'weekday', 'start_time', 'end_time', 'room']
        widgets = {'start_time': TimeInput(), 'end_time': TimeInput()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['offering'].queryset = CourseOffering.objects.select_related('course', 'term')

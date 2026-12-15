import datetime

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

from academics.models import CourseOffering, Term
from accounts.permissions import AdminRequiredMixin
from core.views import PageContextMixin, SafeDeleteView, SearchListView

from .forms import SlotForm
from .models import ScheduleSlot
from .selectors import slots_for
from .services import build_week


class WeekView(LoginRequiredMixin, TemplateView):
    template_name = 'schedule/week.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        slots = slots_for(self.request.user)
        term = Term.current()
        if term:
            slots = slots.filter(offering__term=term)
        context['week'] = build_week(slots)
        context['weekday_names'] = dict(ScheduleSlot.Weekday.choices)
        context['term'] = term
        context['today_weekday'] = datetime.date.today().weekday()
        return context


class SlotListView(AdminRequiredMixin, SearchListView):
    template_name = 'schedule/slot_list.html'
    queryset = ScheduleSlot.objects.select_related('offering__course', 'offering__term', 'offering__instructor__user')
    search_fields = ('room', 'offering__course__code', 'offering__course__name', 'offering__group_name')
    filter_params = {'offering': 'offering_id', 'weekday': 'weekday'}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['offerings'] = CourseOffering.objects.select_related('course', 'term')
        context['weekdays'] = ScheduleSlot.Weekday.choices
        return context


class SlotFormMixin(AdminRequiredMixin, PageContextMixin, SuccessMessageMixin):
    form_class = SlotForm
    template_name = 'crud/form.html'
    cancel_url = reverse_lazy('schedule:slot_list')
    success_url = reverse_lazy('schedule:slot_list')


class SlotCreateView(SlotFormMixin, CreateView):
    page_title = 'New class time'
    success_message = 'Class time added.'


class SlotUpdateView(SlotFormMixin, UpdateView):
    queryset = ScheduleSlot.objects.select_related('offering__course', 'offering__term')
    page_title = 'Edit class time'
    success_message = 'Class time saved.'


class SlotDeleteView(AdminRequiredMixin, SafeDeleteView):
    queryset = ScheduleSlot.objects.select_related('offering__course', 'offering__term')
    page_title = 'Delete class time'
    success_message = 'Class time deleted.'
    success_url = reverse_lazy('schedule:slot_list')

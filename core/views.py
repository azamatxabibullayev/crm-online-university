from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import ProtectedError, Q
from django.http import HttpResponseRedirect
from django.views.generic import DeleteView, ListView


class PageContextMixin:
    page_title = ''
    submit_label = 'Save'
    cancel_url = None

    def get_cancel_url(self):
        return self.cancel_url

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = self.page_title
        context['submit_label'] = self.submit_label
        context['cancel_url'] = self.get_cancel_url()
        return context


class SearchListView(ListView):
    paginate_by = 20
    search_fields = ()
    filter_params = {}

    def get_queryset(self):
        queryset = super().get_queryset()
        return self.apply_filters(self.apply_search(queryset))

    def get_query(self):
        return self.request.GET.get('q', '').strip()

    def apply_search(self, queryset):
        query = self.get_query()
        if not query or not self.search_fields:
            return queryset
        condition = Q()
        for field in self.search_fields:
            condition |= Q(**{f'{field}__icontains': query})
        return queryset.filter(condition)

    def apply_filters(self, queryset):
        for param, lookup in self.filter_params.items():
            value = self.request.GET.get(param, '').strip()
            if not value:
                continue
            try:
                queryset = queryset.filter(**{lookup: value})
            except (ValueError, ValidationError):
                continue
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.get_query()
        context['filters'] = {param: self.request.GET.get(param, '') for param in self.filter_params}
        return context


class SafeDeleteView(PageContextMixin, DeleteView):
    template_name = 'crud/confirm_delete.html'
    success_message = 'Deleted.'
    protected_message = 'This record is in use and cannot be deleted.'
    warning = ''

    def get_cancel_url(self):
        return self.get_success_url()

    def delete_object(self):
        self.object.delete()

    def form_valid(self, form):
        success_url = self.get_success_url()
        try:
            self.delete_object()
        except ProtectedError:
            messages.error(self.request, self.protected_message)
        else:
            messages.success(self.request, self.success_message)
        return HttpResponseRedirect(success_url)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['warning'] = self.warning
        return context

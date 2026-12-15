from django.urls import path

from . import views

app_name = 'schedule'

urlpatterns = [
    path('schedule/', views.WeekView.as_view(), name='week'),
    path('schedule/manage/', views.SlotListView.as_view(), name='slot_list'),
    path('schedule/manage/new/', views.SlotCreateView.as_view(), name='slot_create'),
    path('schedule/manage/<int:pk>/edit/', views.SlotUpdateView.as_view(), name='slot_update'),
    path('schedule/manage/<int:pk>/delete/', views.SlotDeleteView.as_view(), name='slot_delete'),
]

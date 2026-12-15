from django.urls import path

from . import views

app_name = 'studentrequests'

urlpatterns = [
    path('study/requests/', views.MyRequestListView.as_view(), name='my_list'),
    path('study/requests/new/', views.RequestCreateView.as_view(), name='create'),
    path('study/requests/<int:pk>/', views.MyRequestDetailView.as_view(), name='detail'),
    path('study/requests/<int:pk>/cancel/', views.RequestCancelView.as_view(), name='cancel'),
    path('review/requests/', views.ReviewListView.as_view(), name='review_list'),
    path('review/requests/<int:pk>/', views.ReviewDetailView.as_view(), name='review_detail'),
    path('review/requests/<int:pk>/decide/', views.DecideView.as_view(), name='decide'),
]

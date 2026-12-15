from django.urls import path

from . import views

app_name = 'analytics'

urlpatterns = [
    path('analytics/', views.OverviewView.as_view(), name='overview'),
    path('analytics/offerings/<int:pk>/', views.OfferingAnalyticsView.as_view(), name='offering'),
]

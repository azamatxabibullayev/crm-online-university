from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('', include('dashboard.urls')),
    path('', include('academics.urls')),
    path('', include('attendance.urls')),
    path('', include('grades.urls')),
    path('', include('studentrequests.urls')),
    path('', include('notifications.urls')),
    path('', include('schedule.urls')),
    path('', include('analytics.urls')),
    path('', include('exports.urls')),
    re_path(
        rf'^{settings.MEDIA_URL.lstrip("/")}(?P<path>.*)$',
        serve,
        {'document_root': settings.MEDIA_ROOT},
    ),
]

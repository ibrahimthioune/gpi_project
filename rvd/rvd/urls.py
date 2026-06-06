

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('client/', include('direction.urls')),
    path('compte/', include('compte.urls')),
    path('institution/', include('direction.direction_urls')),
]

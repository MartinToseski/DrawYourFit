from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api_app.urls')),
]

# In development, redirect the site root to the frontend dev server (Vite)
if settings.DEBUG:
    urlpatterns = [
        path('', RedirectView.as_view(url='http://localhost:5175/', permanent=False)),
    ] + urlpatterns
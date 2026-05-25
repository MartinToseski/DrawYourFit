from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.views.static import serve
from django.urls import re_path
import os

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api_app.urls')),
]

urlpatterns += [
    re_path(
        r'^images_compressed/(?P<path>.*)$',
        serve,
        {
            'document_root': os.path.join(
                settings.BASE_DIR,
                'images_compressed'
            ),
        },
    ),
]
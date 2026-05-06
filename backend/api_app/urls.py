from django.urls import path
from .views import FashionEmbedView

urlpatterns = [
    path('embed/', FashionEmbedView.as_view(), name='fashion-embed'),
]
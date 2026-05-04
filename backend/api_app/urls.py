from django.urls import path
from .views import FashionEmbedView, RunPipelineAPIView, SubmitAPIView, ProductListAPIView

urlpatterns = [
    path('submit/', SubmitAPIView.as_view()),
    path('products/', ProductListAPIView.as_view()),
    path('embed/', FashionEmbedView.as_view(), name='fashion-embed'),
]
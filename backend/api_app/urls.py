from django.urls import path
from .views import RunPipelineAPIView, SubmitAPIView, ProductListAPIView

urlpatterns = [
    path('run-pipeline/', RunPipelineAPIView.as_view()),
    path('submit/', SubmitAPIView.as_view()),
    path('products/', ProductListAPIView.as_view()),
]
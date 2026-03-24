from django.urls import path
from .views import RunPipelineAPIView

urlpatterns = [
    path('run-pipeline/', RunPipelineAPIView.as_view()),
]
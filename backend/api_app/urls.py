from django.urls import path
from .views import RunPipelineAPIView, SubmitAPIView

urlpatterns = [
    path('run-pipeline/', RunPipelineAPIView.as_view()),
    path('submit/', SubmitAPIView.as_view()),
]
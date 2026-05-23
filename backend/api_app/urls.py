from django.urls import path
from .views import SubmitAPIView, ProductListAPIView

urlpatterns = [
    path('submit/', SubmitAPIView.as_view()),
    path('products/', ProductListAPIView.as_view()),
]
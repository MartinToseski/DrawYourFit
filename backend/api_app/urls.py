from django.urls import path
from .views import ImageFileAPIView, ProductListAPIView, SubmitAPIView

urlpatterns = [
    path('submit/', SubmitAPIView.as_view()),
    path('products/', ProductListAPIView.as_view()),
    path('images/<str:image_id>/', ImageFileAPIView.as_view()),
]
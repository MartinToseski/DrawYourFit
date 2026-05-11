from django.urls import path
from .views import FashionEmbedView, RunPipelineAPIView, SubmitAPIView, ProductListAPIView, ScrapedResultsView

urlpatterns = [
    path('submit/', SubmitAPIView.as_view()),
    path('run-pipeline/', RunPipelineAPIView.as_view(), name='run-pipeline'),
    path('products/', ProductListAPIView.as_view()),
    path('embed/', FashionEmbedView.as_view(), name='fashion-embed'),
    path('scraped-results/', ScrapedResultsView.as_view(), name='scraped-results'),
]
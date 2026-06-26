from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('upload/', views.upload_view, name='upload'),
    path('review/', views.review_view, name='review'),
    path('validate/', views.validate_row, name='validate'),
]


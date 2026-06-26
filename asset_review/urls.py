from django.contrib import admin
from django.urls import path, include
from asset_review_app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('asset_review_app.urls')),
]
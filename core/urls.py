from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('manage/upload/', views.admin_upload_view, name='manage_upload'),
    path('manage/logout/', views.admin_logout_view, name='manage_logout'),
]
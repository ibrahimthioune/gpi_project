from django.urls import path

from . import views



urlpatterns = [
 
    path('home_institution/<int:pk>/', views.home_institution, name='home_institution'),
]

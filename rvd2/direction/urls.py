from django.urls import path
from . import views

app_name = 'direction'

urlpatterns = [
    path('', views.home_client, name='home_client'),
    path('creneaux/', views.creneaux_disponibles_json, name='creneaux_disponibles'),
    path('update/<int:pk>/', views.update_rendezvous, name='update_rendezvous'),
    path('delete/<int:pk>/', views.delete_rendezvous, name='delete_rendezvous'),
    
]

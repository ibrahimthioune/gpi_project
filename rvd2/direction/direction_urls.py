from django.urls import path
from . import views

app_name = 'institution'

urlpatterns = [
    path('home/<int:pk>/', views.home_institution, name='home_institution'),
    path('update/<int:pk>/', views.institution_update_rendezvous, name='institution_update_rendezvous'),
    path('horaires/', views.gerer_horaires, name='gerer_horaires'),
]

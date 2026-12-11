from django.urls import path
from . import views

app_name = 'Compte'

urlpatterns = [
   path('', views.first_view, name='fisr_view'),
   path('client/', views.espace_client, name='espase_client'),
   #path('registration', views.register_client, name='registration_client'),
   path('institution/', views.register_institution, name='registration_institution'),
   #path('login', views.login_client, name='login_client'),
   path('logout', views.logout_client, name='logout_client'),
   path('login_institution', views.login_institution, name='login_institution'),
   path('logout_institution', views.logout_institution, name='logout_institution'),
   
  
]

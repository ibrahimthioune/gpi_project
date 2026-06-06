from django.urls import path

from . import views

app_name ='Direction'


urlpatterns = [
    path('', views.home_client, name='home_client'),
   # path('/create', views.create_rendezvous, name='create_rendezvous'),
    path('/update/<int:pk>', views.update_rendezvous, name='update_rendezvous' ),
    path('/home_institution', views.home_institution, name='home_institution'),
]

from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

from django.forms import ModelForm

from django import forms

from direction.models import Client, Institution


class ClientRegistrationForm(UserCreationForm):

    email = forms.EmailField(widget=forms.EmailInput(attrs={ 'class': 'form-control', 'placeholder': 'votre@email.com', 'id': "reg-email" }))
    first_name = forms.CharField(widget=forms.TextInput(attrs={ 'class': 'form-control', 'placeholder': 'Prénom', 'id': "reg-nom" }))
    last_name = forms.CharField(widget=forms.TextInput(attrs={ 'class': 'form-control', 'placeholder': 'Nom', 'id': "reg-prenom" }))
    telephone = forms.CharField(widget=forms.TextInput(attrs={ 'class': 'form-control', 'placeholder': '+222 XX XX XX XX' , 'id': "reg-tel" }))
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={ 'class': 'form-control', 'placeholder': '••••••••' , 'id': "reg-password" }))
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={ 'class': 'form-control', 'placeholder': '••••••••', 'id': "reg-confirm" }))

    class Meta:
        model= Client
        fields = ('first_name', 'last_name', 'email', 'telephone', "password1", "password2")

    

class registerInstitutionForm(ModelForm):
    class Meta:
        model = Institution
        # `admin` est renseigné côté vue avec l'utilisateur connecté :
        # il ne doit jamais pouvoir être choisi par le formulaire.
        exclude = ['admin']

class LoginForm(AuthenticationForm):
   
   username = forms.CharField(widget=forms.TextInput(attrs={ 'class': 'form-control', 'placeholder': 'votre@email.com', 'id': 'admin-username', 'type': 'text' }))
   password = forms.CharField(widget=forms.PasswordInput(attrs={ 'class': 'form-control', 'placeholder': '••••••••', 'id': 'admin-password', 'type': 'password' }))
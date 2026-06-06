from django.contrib import auth
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout

from .form import ClientRegistrationForm,  LoginForm, registerInstitutionForm
from direction.models import Client, Institution

# Create your views here.




def first_view(request):
    return render(request, 'compte/index.html', {})


def espace_client(request):


    form1 = ClientRegistrationForm()
    form2 = LoginForm()

    if request.method=='POST':


        
        
        if 'register' in request.POST:
            form1 = ClientRegistrationForm(request.POST)
            if form1.is_valid():
                first_name = form1.cleaned_data['first_name']
                last_name = form1.cleaned_data['last_name']
                email = form1.cleaned_data['email']
                telephone = form1.cleaned_data['telephone']
                password1 = form1.cleaned_data['password1']
                password2 = form1.cleaned_data['password2']

                if password1 == password2:
                    Client.objects.create_user(username=email, email=email, password=password1, 
                                                first_name=first_name, last_name=last_name, telephone=telephone)
                    
            

        if 'login' in request.POST:
            form2 = LoginForm(request, request.POST)
            if form2.is_valid():
            
                username = request.POST.get('username')
                password = request.POST.get('password')

                user = authenticate(request, username=username, password=password)
                
                if user is not None:
                    auth.login(request, user)
                    return redirect('Direction:home_client')



    return render(request, 'compte/Client.html', {'form1':form1,'form2':form2})


 



def register_institution(request):
    if request.method == 'POST':
        form = registerInstitutionForm(request.POST)
        if form.is_valid():
           form.save()
           return HttpResponse('enregistrement rekk')
    else:
        form = registerInstitutionForm()

    return render(request, 'compte/Admin.html', {'form': form })





def logout_client(request):
    logout(request)
    return redirect('Compte:espase_client')


def login_institution(request):
    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(request, request.POST)
        if form.is_valid():
            username = request.POST.get('username')
            password = request.POST.get('password')

            user = authenticate(request, username=username, password=password)

            if user is not None:
                auth.login(request, user)
                return redirect('')
            
    return render(request, 'base.html', {'form':form})



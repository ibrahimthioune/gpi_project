from django.contrib import auth
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .form import ClientRegistrationForm, LoginForm, registerInstitutionForm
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
                email = form1.cleaned_data['email']

                if Client.objects.filter(username=email).exists():
                    form1.add_error('email', 'Un compte existe déjà avec cet email.')
                else:
                    Client.objects.create_user(
                        username=email,
                        email=email,
                        password=form1.cleaned_data['password1'],
                        first_name=form1.cleaned_data['first_name'],
                        last_name=form1.cleaned_data['last_name'],
                        telephone=form1.cleaned_data['telephone'],
                    )

        if 'login' in request.POST:
            form2 = LoginForm(request, request.POST)
            if form2.is_valid():
                auth.login(request, form2.get_user())
                return redirect('direction:home_client')



    return render(request, 'compte/Client.html', {'form1':form1,'form2':form2})


 



@login_required(login_url='Compte:espase_client')
def register_institution(request):
    institution_existante = Institution.objects.filter(admin=request.user).first()
    if institution_existante is not None:
        return redirect('institution:home_institution', pk=institution_existante.pk)

    if request.method == 'POST':
        form = registerInstitutionForm(request.POST)
        if form.is_valid():
            institution = form.save(commit=False)
            institution.admin = request.user
            institution.save()
            return redirect('institution:home_institution', pk=institution.pk)
    else:
        form = registerInstitutionForm()

    return render(request, 'compte/register_institution.html', {'form': form })





def logout_client(request):
    logout(request)
    return redirect('Compte:espase_client')


def login_institution(request):
    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(request, request.POST)
        if form.is_valid():
            user = form.get_user()
            institution = Institution.objects.filter(admin=user).first()

            if institution is None:
                form.add_error(None, "Ce compte n'est pas associé à une institution.")
            else:
                auth.login(request, user)
                return redirect('institution:home_institution', pk=institution.pk)

    return render(request, 'compte/Admin.html', {'form':form})




def logout_institution(request):
    logout(request)
    return redirect('Compte:login_institution')



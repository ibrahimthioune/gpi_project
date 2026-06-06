from django.shortcuts import  render, get_object_or_404
from .models import RendezVous, Client, Institution
from .form import CreationRendezVousForm, ModifierRendezVousForm
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse



# Create your views here.

@login_required(login_url='Compte:espase_client')
def home_client(request, pk=0):


    user = Client.objects.get(id=request.user.id)

    rdvs = RendezVous.objects.select_related('client').filter(client=user).all()

    
    print(rdvs)

    rdvs_confirme= []
    rdvs_enattente=[]
    rdvs_annule=[]

    for rdv in rdvs:
        if rdv.statut=='confirmé':
            rdvs_confirme.append(rdv)
        elif rdv.statut=='En attente':
            rdvs_enattente.append(rdv)
        elif rdv.statut=='Annulé':
            rdvs_annule.append(rdv)


    
    Cform = CreationRendezVousForm()
    
    Mform= CreationRendezVousForm()


    if request.method == 'POST':

        if 'create' in request.POST: 

            if request.method == 'POST':
                Cform = CreationRendezVousForm(request.POST)
                if Cform.is_valid():
                    
                    email_institu = Cform.cleaned_data['institution']
                    

                    institu = Institution.objects.filter(nom=email_institu).first()
                

                    if institu is None:
                        return HttpResponse('institution non trouve')
                    

                    rdv =RendezVous.objects.create(
                        client=Client.objects.get(username=request.user),
                        institution= institu,
                        motif=Cform.cleaned_data['motif'],
                        date=Cform.cleaned_data['date'],
                        heure=Cform.cleaned_data['heure']
                    )



        if 'modifier' in request.POST:
            try:
                rdv = get_object_or_404(RendezVous, pk=pk)
            except:
                return HttpResponse('not found')
          
           
            Mform= RendezVousForm(request.POST, instance=rdv)
            if Mform.is_valid():
                Mform.save()



    return render(request, 'direction/dashboard_client.html', {'rdvs':rdvs, 'user':user, 
                                                               'rvc':rdvs_confirme,
                                                               'rve':rdvs_enattente, 
                                                               'rva': rdvs_annule,
                                                                'Cform': Cform })


def home_institution(request, pk):

    institution = Institution.objects.get(id=pk)

    rdvs = RendezVous.objects.select_related('institution').filter(institution=institution).all()

    


    return render(request, 'base.html', {'rdvs': rdvs })




# def create_rendezvous(request):
#     
    
           
#         return HttpResponse("Rendez-vous créé avec succès !")

    
#     return render(request, 'base.html', {'form':form})




def update_rendezvous(request, pk):
    
    return render(request, 'base.html', {'form':form})





def Delete_rendezvous(request, pk):
    try:
        rdv = get_object_or_404(RendezVous, pk=pk)

    except:
        return HttpResponse('not found')
    
    rdv.delete()
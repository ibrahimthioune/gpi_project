from datetime import date

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .creneaux import creneaux_disponibles
from .form import (
    CreationRendezVousForm,
    HoraireOuvertureForm,
    IndisponibiliteForm,
    ModifierRendezVousForm,
    RepondreRendezVousForm,
)
from .models import (
    Client,
    HoraireOuverture,
    Indisponibilite,
    Institution,
    JOURS_SEMAINE,
    RendezVous,
)


def _peut_gerer_institution(user, institution):
    """Autorise le superutilisateur ou l'administrateur de l'institution."""
    return user.is_superuser or institution.admin_id == user.pk


# Create your views here.

@login_required(login_url='Compte:espase_client')
def home_client(request, pk=0):
    user = Client.objects.get(pk=request.user.pk)
    rdvs = RendezVous.objects.select_related('client').filter(client=user).order_by('-date_creation')

    rdv_confirmes = [rdv for rdv in rdvs if rdv.statut == 'CONFIRME']
    rdv_attente = [rdv for rdv in rdvs if rdv.statut == 'EN_ATTENTE']
    rdv_annules = [rdv for rdv in rdvs if rdv.statut == 'ANNULE']

    form_creation = CreationRendezVousForm()

    if request.method == 'POST':
        form_creation = CreationRendezVousForm(request.POST)
        if form_creation.is_valid():
            try:
                with transaction.atomic():
                    rdv = form_creation.save(commit=False)
                    rdv.client = user
                    rdv.save()
            except IntegrityError:
                form_creation.add_error(
                    None,
                    "Ce créneau vient d'être réservé. Choisissez-en un autre."
                )
            else:
                return redirect('direction:home_client')

    return render(request, 'direction/dashboard_client.html', {
        'rdvs': rdvs,
        'user': user,
        'rdv_confirmes': rdv_confirmes,
        'rdv_attente': rdv_attente,
        'rdv_annules': rdv_annules,
        'form_creation': form_creation,
    })


@login_required(login_url='Compte:espase_client')
def creneaux_disponibles_json(request):
    """Endpoint AJAX utilisé par le dashboard client pour lister les heures libres."""
    institution_id = request.GET.get('institution')
    date_str = request.GET.get('date')

    if not institution_id or not date_str:
        return JsonResponse({'creneaux': [], 'erreur': 'Paramètres manquants.'}, status=400)

    institution = get_object_or_404(Institution, pk=institution_id)

    try:
        date_demandee = date.fromisoformat(date_str)
    except ValueError:
        return JsonResponse({'creneaux': [], 'erreur': 'Date invalide.'}, status=400)

    slots = creneaux_disponibles(institution, date_demandee)
    return JsonResponse({
        'creneaux': [
            {'valeur': slot.strftime('%H:%M'), 'label': slot.strftime('%H:%M')}
            for slot in slots
        ]
    })


@login_required(login_url='Compte:espase_client')
def update_rendezvous(request, pk):
    rdv = get_object_or_404(RendezVous, pk=pk)
    if not (request.user.is_superuser or rdv.client_id == request.user.pk):
        raise PermissionDenied("Vous ne pouvez modifier que vos propres rendez-vous.")

    if request.method == 'POST':
        form = ModifierRendezVousForm(request.POST, instance=rdv)
        if form.is_valid():
            form.save()
            return redirect('direction:home_client')
    else:
        form = ModifierRendezVousForm(instance=rdv)
    return render(request, 'direction/update_rdv.html', {'form': form, 'rdv': rdv})




@login_required(login_url='Compte:espase_client')
@require_POST
def delete_rendezvous(request, pk):
    rdv = get_object_or_404(RendezVous, pk=pk)
    if not (request.user.is_superuser or rdv.client_id == request.user.pk):
        raise PermissionDenied("Vous ne pouvez annuler que vos propres rendez-vous.")

    rdv.delete()
    return redirect('direction:home_client')









@login_required(login_url='Compte:login_institution')
def home_institution(request, pk):
    institution = get_object_or_404(Institution, pk=pk)
    if not _peut_gerer_institution(request.user, institution):
        raise PermissionDenied("Vous n'avez pas accès à cette institution.")

    rdvs = RendezVous.objects.select_related('client', 'institution').filter(
        institution=institution
    ).order_by('-date_creation')

    rdvs_confirmes = [rdv for rdv in rdvs if rdv.statut == 'CONFIRME']
    rdvs_attente = [rdv for rdv in rdvs if rdv.statut == 'EN_ATTENTE']
    rdvs_annules = [rdv for rdv in rdvs if rdv.statut == 'ANNULE']

    return render(request, 'direction/hom_institution.html', {
        'rdvs': rdvs,
        'institution': institution,
        'rdvs_confirmes': rdvs_confirmes,
        'rdvs_attente': rdvs_attente,
        'rdvs_annules': rdvs_annules,
    })


@login_required(login_url='Compte:login_institution')
def institution_update_rendezvous(request, pk):
    rdv = get_object_or_404(RendezVous, pk=pk)
    if not _peut_gerer_institution(request.user, rdv.institution):
        raise PermissionDenied("Vous ne pouvez pas modifier ce rendez-vous.")

    if request.method == 'POST':
        form = RepondreRendezVousForm(request.POST, instance=rdv)
        if form.is_valid():
            form.save()
            return redirect('institution:home_institution', pk=rdv.institution.pk)
    else:
        form = RepondreRendezVousForm(instance=rdv)
    return render(request, 'direction/update_rdv_institution.html', {'form': form, 'rdv': rdv})











@login_required(login_url='Compte:login_institution')
def gerer_horaires(request):
    """Planning de l'institution : horaires hebdomadaires et fermetures ponctuelles."""
    institution = Institution.objects.filter(admin=request.user).first()
    if institution is None:
        raise PermissionDenied("Vous n'avez pas d'institution associée à ce compte.")

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'indisponibilite':
            form_horaire = HoraireOuvertureForm()
            form_indisponibilite = IndisponibiliteForm(request.POST)
            if form_indisponibilite.is_valid():
                indisponibilite = form_indisponibilite.save(commit=False)
                indisponibilite.institution = institution
                indisponibilite.save()
                return redirect('institution:gerer_horaires')

        elif action == 'supprimer_indisponibilite':
            pk = request.POST.get('pk')
            Indisponibilite.objects.filter(pk=pk, institution=institution).delete()
            return redirect('institution:gerer_horaires')

        else:
            form_horaire = HoraireOuvertureForm(request.POST)
            form_indisponibilite = IndisponibiliteForm()
            if form_horaire.is_valid():
                donnees = form_horaire.cleaned_data
                HoraireOuverture.objects.update_or_create(
                    institution=institution,
                    jour_semaine=donnees['jour_semaine'],
                    defaults={
                        'heure_debut': donnees['heure_debut'],
                        'heure_fin': donnees['heure_fin'],
                        'duree_creneau': donnees['duree_creneau'],
                        'actif': donnees['actif'],
                    },
                )
                return redirect('institution:gerer_horaires')
    else:
        form_horaire = HoraireOuvertureForm()
        form_indisponibilite = IndisponibiliteForm()

    horaires = institution.horaires.all()
    horaires_par_jour = {horaire.jour_semaine: horaire for horaire in horaires}
    planning = [
        (jour, libelle, horaires_par_jour.get(jour))
        for jour, libelle in JOURS_SEMAINE
    ]

    return render(request, 'direction/gerer_horaires.html', {
        'institution': institution,
        'planning': planning,
        'indisponibilites': institution.indisponibilites.all(),
        'form_horaire': form_horaire,
        'form_indisponibilite': form_indisponibilite,
    })


@login_required(login_url='Compte:login_institution')
def home_admin(request):
    """Dashboard administrateur pour les institutions"""
    if not request.user.is_staff:
        raise PermissionDenied("Accès réservé aux administrateurs.")

    institutions = Institution.objects.all()
    clients = Client.objects.all()
    rendez_vous = RendezVous.objects.select_related('client', 'institution').order_by('-date_creation')

    rdv_confirmes = [rdv for rdv in rendez_vous if rdv.statut == 'CONFIRME']

    return render(request, 'direction/dashboard_admin.html', {
        'institutions': institutions,
        'clients': clients,
        'rendez_vous': rendez_vous,
        'rdv_confirmes': rdv_confirmes,
    })

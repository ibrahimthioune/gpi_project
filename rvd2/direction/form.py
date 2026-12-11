from datetime import date as date_type

from django import forms
from django.forms import ModelForm
from django.utils import timezone

from .creneaux import creneaux_disponibles, time_from_string
from .models import HoraireOuverture, Indisponibilite, Institution, RendezVous


def _parse_date(value):
    """Convertit une date ISO (YYYY-MM-DD) en `date`, ou None."""
    if not value:
        return None
    try:
        return date_type.fromisoformat(str(value))
    except ValueError:
        return None


def _choix_creneaux(institution_id, date_value, exclure_rdv=None):
    """Construit les choix du champ `heure` à partir des créneaux libres."""
    choix = [('', '--- Choisissez une institution et une date ---')]

    if not institution_id or date_value is None:
        return choix

    try:
        institution = Institution.objects.get(pk=institution_id)
    except (Institution.DoesNotExist, TypeError, ValueError):
        return choix

    creneaux = creneaux_disponibles(institution, date_value, exclure_rdv=exclure_rdv)
    if not creneaux:
        return [('', 'Aucun créneau disponible pour cette date')]

    for slot in creneaux:
        valeur = slot.strftime('%H:%M')
        choix.append((valeur, valeur))
    return choix


class CreationRendezVousForm(ModelForm):
    institution = forms.ModelChoiceField(
        queryset=Institution.objects.all(),
        widget=forms.Select(attrs={
            'class': 'form-control',
            'placeholder': "nom de l'institution",
            'id': 'c-service',
        }),
    )

    motif = forms.CharField(widget=forms.Textarea(attrs={
        'class': 'form-control',
        'placeholder': 'Motif du rendez-vous...',
        'id': 'c-notes',
        'rows': 2,
    }))

    date = forms.DateField(widget=forms.DateInput(attrs={
        'class': 'form-control',
        'placeholder': 'la date',
        'type': 'date',
        'id': 'c-date',
    }))

    heure = forms.ChoiceField(
        choices=[],
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'c-heure'}),
    )

    class Meta:
        model = RendezVous
        fields = ['institution', 'motif', 'date', 'heure']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        donnees = self.data if self.is_bound else {}
        institution_id = donnees.get('institution')
        date_value = _parse_date(donnees.get('date'))
        self.fields['heure'].choices = _choix_creneaux(institution_id, date_value)

    def clean_date(self):
        value = self.cleaned_data['date']
        if value < timezone.localdate():
            raise forms.ValidationError("La date ne peut pas être dans le passé.")
        return value

    def clean(self):
        cleaned_data = super().clean()
        institution = cleaned_data.get('institution')
        rdv_date = cleaned_data.get('date')
        heure = cleaned_data.get('heure')

        if institution and rdv_date and heure:
            slot = time_from_string(heure)
            if slot not in creneaux_disponibles(institution, rdv_date):
                raise forms.ValidationError(
                    "Ce créneau n'est pas disponible. Choisissez une autre heure."
                )
        return cleaned_data


class ModifierRendezVousForm(ModelForm):
    institution = forms.ModelChoiceField(
        queryset=Institution.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'm-service'}),
    )
    motif = forms.CharField(widget=forms.Textarea(attrs={
        'class': 'form-control', 'placeholder': 'le motif....'
    }))
    date = forms.DateField(widget=forms.DateInput(attrs={
        'class': 'form-control', 'type': 'date', 'id': 'm-date'
    }))
    heure = forms.ChoiceField(
        choices=[],
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'm-heure'}),
    )

    class Meta:
        model = RendezVous
        fields = ['institution', 'motif', 'date', 'heure']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        donnees = self.data if self.is_bound else {}

        institution_id = donnees.get('institution')
        raw_date = donnees.get('date')
        if self.instance.pk:
            institution_id = institution_id or self.instance.institution_id
            raw_date = raw_date or (
                self.instance.date.isoformat() if self.instance.date else None
            )

        self.fields['heure'].choices = _choix_creneaux(
            institution_id,
            _parse_date(raw_date),
            exclure_rdv=self.instance.pk if self.instance.pk else None,
        )

    def clean_date(self):
        value = self.cleaned_data['date']
        if value < timezone.localdate():
            raise forms.ValidationError("La date ne peut pas être dans le passé.")
        return value

    def clean(self):
        cleaned_data = super().clean()
        institution = cleaned_data.get('institution')
        rdv_date = cleaned_data.get('date')
        heure = cleaned_data.get('heure')

        if institution and rdv_date and heure:
            slot = time_from_string(heure)
            if slot not in creneaux_disponibles(
                institution, rdv_date, exclure_rdv=self.instance.pk
            ):
                raise forms.ValidationError(
                    "Ce créneau n'est pas disponible. Choisissez une autre heure."
                )
        return cleaned_data


class RepondreRendezVousForm(ModelForm):
    statut = forms.ChoiceField(
        choices=RendezVous.STATUT_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'r-statut'})
    )

    class Meta:
        model = RendezVous
        fields = ['statut']

    def clean(self):
        cleaned_data = super().clean()
        statut = cleaned_data.get('statut')

        if statut and statut != 'ANNULE' and self.instance.pk:
            conflit = RendezVous.objects.filter(
                institution=self.instance.institution,
                date=self.instance.date,
                heure=self.instance.heure,
                statut__in=['EN_ATTENTE', 'CONFIRME'],
            ).exclude(pk=self.instance.pk).exists()

            if conflit:
                raise forms.ValidationError(
                    "Un autre rendez-vous actif occupe déjà ce créneau."
                )
        return cleaned_data


class HoraireOuvertureForm(ModelForm):
    duree_creneau = forms.IntegerField(
        min_value=5,
        max_value=240,
        label="Durée d'un créneau (minutes)"
    )

    class Meta:
        model = HoraireOuverture
        fields = ['jour_semaine', 'heure_debut', 'heure_fin', 'duree_creneau', 'actif']
        widgets = {
            'heure_debut': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'heure_fin': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'jour_semaine': forms.Select(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        debut = cleaned_data.get('heure_debut')
        fin = cleaned_data.get('heure_fin')

        if debut and fin and fin <= debut:
            raise forms.ValidationError(
                "L'heure de fin doit être postérieure à l'heure de début."
            )
        return cleaned_data


class IndisponibiliteForm(ModelForm):
    class Meta:
        model = Indisponibilite
        fields = ['date', 'heure', 'motif']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'heure': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'motif': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Ex. jour férié'
            }),
        }

    def clean_date(self):
        value = self.cleaned_data['date']
        if value < timezone.localdate():
            raise forms.ValidationError("La date ne peut pas être dans le passé.")
        return value

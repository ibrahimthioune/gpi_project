from django.forms import ModelForm
from django import forms
from . models import Institution

from .models import RendezVous



class CreationRendezVousForm(ModelForm):

    



    institution = forms.ModelChoiceField(
       queryset= Institution.objects.all(),
        widget=forms.Select(attrs={'class' : 'form-control', 
                                   'placeholder': "nom de l'institution", 
                                   'id': "c-service"}))
    

    motif =forms.CharField(widget=forms.Textarea(attrs={'class' : 'form-control', 
                                                        'placeholder' : "Motif du rendez-vous...", 
                                                        'id' :"c-notes", 
                                                        'rows': 2}))
    
    
    date= forms.DateField(widget=forms.DateInput(attrs={
        'class' : 'form-control',
        'placeholder': 'la date',
        'type':"date",
        'id':"c-date"
       

    }))

    heure = forms.TimeField(widget=forms.TimeInput(attrs={
        'class': 'form-control',
        'id': 'c-heure',
        'type': 'time'
    }))

    class Meta:
        model = RendezVous
        fields = [ 'institution', 'motif' ,'date']






class ModifierRendezVousForm(ModelForm):
    institution = forms.CharField(widget=forms.TextInput(attrs={'class' : 'form-control', 'placeholder': "nom de l'institution"}))
    motif =forms.CharField(widget=forms.Textarea(attrs={'class' : 'form-control', 'placeholder' : 'le motif....'}))
    date_heure = forms.DateTimeField(widget=forms.DateTimeInput(attrs={
        'class' : 'form-control',
        'placeholder': 'la date'

    }))

    class Meta:
        model = RendezVous
        fields = [ 'institution', 'motif' ,'date_heure']



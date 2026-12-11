from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    Client,
    HoraireOuverture,
    Indisponibilite,
    Institution,
    RendezVous,
)


@admin.register(Institution)
class InstitutionAdmin(admin.ModelAdmin):
    list_display = ('admin','nom', 'type_institution', 'email', 'telephone', 'ville')
    search_fields = ('nom', 'email', 'ville')
    list_filter = ('type_institution', 'ville')
    fieldsets = (
        ('Informations générales', {
            'fields': ('admin','nom', 'type_institution', 'email', 'telephone'),
        }),
        ('Localisation', {
            'fields': ('adresse', 'ville', 'code_postal', 'pays'),
        }),
        ('Supplémentaires', {
            'fields': ('description', 'site_web'),
        }),
    )


@admin.register(Client)
class ClientAdmin(UserAdmin):
    list_display = ('username', 'first_name', 'last_name', 'email', 'telephone', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    list_filter = ('is_staff', 'is_active', 'date_joined')
    # UserAdmin gère correctement le hachage du mot de passe.
    fieldsets = UserAdmin.fieldsets + (
        ('Contact', {
            'fields': ('telephone',),
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Contact', {
            'fields': ('telephone',),
        }),
    )


@admin.register(HoraireOuverture)
class HoraireOuvertureAdmin(admin.ModelAdmin):
    list_display = ('institution', 'jour_semaine', 'heure_debut', 'heure_fin', 'duree_creneau', 'actif')
    list_filter = ('actif', 'jour_semaine', 'institution')


@admin.register(Indisponibilite)
class IndisponibiliteAdmin(admin.ModelAdmin):
    list_display = ('institution', 'date', 'heure', 'motif')
    list_filter = ('institution', 'date')


@admin.register(RendezVous)
class RendezVousAdmin(admin.ModelAdmin):
    list_display = ('client', 'institution', 'date', 'heure', 'statut', 'date_creation')
    search_fields = ('client__username', 'institution__nom', 'motif')
    list_filter = ('statut', 'date', 'institution')
    readonly_fields = ('date_creation',)
    fieldsets = (
        ('Client & Institution', {
            'fields': ('client', 'institution'),
        }),
        ('Détails', {
            'fields': ('date', 'heure', 'motif'),
        }),
        ('Statut', {
            'fields': ('statut',),
        }),
        ('Dates', {
            'fields': ('date_creation',),
        }),
    )
    actions = ['mark_as_confirmed', 'mark_as_pending', 'mark_as_cancelled']

    def mark_as_confirmed(self, request, queryset):
        queryset.update(statut='CONFIRME')
        self.message_user(request, 'Rendez-vous marqués comme confirmés.')

    def mark_as_pending(self, request, queryset):
        queryset.update(statut='EN_ATTENTE')
        self.message_user(request, 'Rendez-vous marqués comme en attente.')

    def mark_as_cancelled(self, request, queryset):
        queryset.update(statut='ANNULE')
        self.message_user(request, 'Rendez-vous marqués comme annulés.')

    mark_as_confirmed.short_description = 'Marquer comme Confirmé'
    mark_as_pending.short_description = 'Marquer comme En attente'
    mark_as_cancelled.short_description = 'Marquer comme Annulé'

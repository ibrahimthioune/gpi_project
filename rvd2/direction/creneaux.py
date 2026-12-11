"""Calcul des créneaux de rendez-vous réellement disponibles."""

from datetime import datetime, time

from django.utils import timezone

from .models import HoraireOuverture, Indisponibilite, RendezVous


def en_minutes(value: time) -> int:
    """Convertit un `time` en nombre de minutes depuis minuit."""
    return value.hour * 60 + value.minute


def depuis_minutes(value: int) -> time:
    """Convertit un nombre de minutes en `time`."""
    return time(hour=value // 60, minute=value % 60)


def time_from_string(value):
    """Parse une heure au format HH:MM (retourne None si invalide)."""
    if not value:
        return None
    try:
        return datetime.strptime(str(value), '%H:%M').time()
    except (TypeError, ValueError):
        return None


def creneaux_disponibles(institution, date, exclure_rdv=None):
    """
    Renvoie la liste des heures (`datetime.time`) disponibles pour une
    institution à une date donnée.

    `exclure_rdv` permet d'ignorer le RDV en cours de modification.
    """
    if institution is None or date is None:
        return []

    aujourd_hui = timezone.localdate()
    if date < aujourd_hui:
        return []

    horaire = HoraireOuverture.objects.filter(
        institution=institution,
        jour_semaine=date.weekday(),
        actif=True,
    ).first()

    if horaire is None:
        return []

    debut = en_minutes(horaire.heure_debut)
    fin = en_minutes(horaire.heure_fin)
    duree = horaire.duree_creneau

    if fin <= debut or duree <= 0:
        return []

    # Journée entièrement fermée.
    if Indisponibilite.objects.filter(
        institution=institution, date=date, heure__isnull=True
    ).exists():
        return []

    creneaux_bloques = set(
        Indisponibilite.objects.filter(
            institution=institution, date=date, heure__isnull=False
        ).values_list('heure', flat=True)
    )

    rendez_vous = RendezVous.objects.filter(
        institution=institution, date=date
    ).exclude(statut='ANNULE')

    if exclure_rdv is not None:
        rendez_vous = rendez_vous.exclude(pk=exclure_rdv)

    creneaux_occupes = set(rendez_vous.values_list('heure', flat=True))

    # Pour aujourd'hui, on masque les créneaux déjà passés.
    maintenant = None
    if date == aujourd_hui:
        maintenant = en_minutes(timezone.localtime().time())

    disponibles = []
    for debut_creneau in range(debut, fin - duree + 1, duree):
        slot = depuis_minutes(debut_creneau)
        if slot in creneaux_bloques or slot in creneaux_occupes:
            continue
        if maintenant is not None and debut_creneau <= maintenant:
            continue
        disponibles.append(slot)

    return disponibles

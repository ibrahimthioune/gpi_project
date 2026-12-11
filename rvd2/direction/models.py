from django.db import models
from django.contrib.auth.models import AbstractUser


JOURS_SEMAINE = [
    (0, 'Lundi'),
    (1, 'Mardi'),
    (2, 'Mercredi'),
    (3, 'Jeudi'),
    (4, 'Vendredi'),
    (5, 'Samedi'),
    (6, 'Dimanche'),
]






class Client(AbstractUser):
    telephone = models.CharField(max_length=20)

    def __str__(self) -> str:
        return self.username




class Institution(models.Model):
    nom = models.CharField(max_length=255)
    adresse = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    admin = models.OneToOneField(Client, on_delete=models.CASCADE, related_name='institution_admin', blank=True, null=True)

    TYPE_INSTITUTION = [
        ('SANTE', 'Établissement de santé'),
        ('ADMINISTRATION', 'Administration'),
        ('EDUCATION', 'Éducation'),
        ('SERVICES', 'Service public'),
        ('AUTRE', 'Autre'),
    ]

    type_institution = models.CharField(
        max_length=50,
        choices=TYPE_INSTITUTION
    )

    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20)
    site_web = models.URLField(blank=True, null=True)

    ville = models.CharField(max_length=255, blank=True, null=True)
    code_postal = models.CharField(max_length=20, blank=True, null=True)
    pays = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self) -> str:
        return self.nom


class HoraireOuverture(models.Model):
    """Créneaux horaires récurrents d'une institution, par jour de la semaine."""

    institution = models.ForeignKey(
        Institution,
        on_delete=models.CASCADE,
        related_name='horaires'
    )
    jour_semaine = models.IntegerField(choices=JOURS_SEMAINE)
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    duree_creneau = models.PositiveSmallIntegerField(
        default=30,
        help_text="Durée d'un créneau en minutes"
    )
    actif = models.BooleanField(default=True)

    class Meta:
        ordering = ['jour_semaine']
        constraints = [
            models.UniqueConstraint(
                fields=['institution', 'jour_semaine'],
                name='unique_horaire_par_jour'
            ),
        ]

    def __str__(self) -> str:
        jour = dict(JOURS_SEMAINE).get(self.jour_semaine, '?')
        return f"{jour} : {self.heure_debut} – {self.heure_fin} ({self.duree_creneau} min)"


class Indisponibilite(models.Model):
    """Fermeture ponctuelle d'une journée ou d'un créneau précis."""

    institution = models.ForeignKey(
        Institution,
        on_delete=models.CASCADE,
        related_name='indisponibilites'
    )
    date = models.DateField()
    heure = models.TimeField(
        blank=True,
        null=True,
        help_text="Laisser vide pour bloquer toute la journée"
    )
    motif = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ['date', 'heure']

    def __str__(self) -> str:
        if self.heure is None:
            return f"{self.date} : fermeture de la journée"
        return f"{self.date} à {self.heure} : indisponible"


class RendezVous(models.Model):

    STATUT_CHOICES = [
        ('CONFIRME', 'Confirmé'),
        ('ANNULE', 'Annulé'),
        ('EN_ATTENTE', 'En attente'),
    ]

    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name='rendez_vous'
    )

    institution = models.ForeignKey(
        Institution,
        on_delete=models.CASCADE,
        related_name='rendez_vous'
    )

    date = models.DateField()
    heure = models.TimeField()
    motif = models.CharField(max_length=255)

    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='EN_ATTENTE'
    )

    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            # Un créneau ne peut être occupé que par un RDV actif.
            # Les RDV annulés libèrent donc automatiquement le créneau.
            models.UniqueConstraint(
                fields=['institution', 'date', 'heure'],
                condition=~models.Q(statut='ANNULE'),
                name='unique_rdv_actif_par_creneau'
            ),
        ]

    def __str__(self) -> str:
        return (
            f"Rendez-vous de {self.client.first_name} {self.client.last_name} "
            f"à {self.institution} "
            f"le {self.date} à {self.heure}"
        )
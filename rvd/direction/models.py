from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings



class Institution(models.Model):
    nom = models.CharField(max_length=255)
    adresse = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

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

    def __str__(self) -> str :
        return str(self.nom)



class Client(AbstractUser):
    telephone = models.CharField(max_length=20)

    def __str__(self) -> str:
        return self.username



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

    def __str__(self) -> str:
        return (
            f"Rendez-vous de {self.client.first_name} {self.client.last_name} "
            f"à {self.institution} "
            f"le {self.date} à {self.heure}"
        )
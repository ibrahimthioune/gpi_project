#!/usr/bin/env python
"""
Initialise les données de test pour RVD Intelligent.
À exécuter après les migrations: python manage.py shell < load_test_data.py
"""

from direction.models import Client, HoraireOuverture, Institution, RendezVous
from datetime import date, timedelta, time

# Créer institutions
print("Création des institutions...")
inst1, _ = Institution.objects.get_or_create(
    nom='Hôpital Central',
    defaults={
        'adresse': 'Rue Ibn Sina, Nouakchott',
        'email': 'hopital@example.com',
        'telephone': '+222 45 25 30 00',
        'type_institution': 'SANTE',
        'ville': 'Nouakchott',
        'pays': 'Mauritanie',
    }
)
print(f"✓ {inst1.nom}")

inst2, _ = Institution.objects.get_or_create(
    nom='Préfecture',
    defaults={
        'adresse': 'Avenue Nasser',
        'email': 'prefecture@example.com',
        'telephone': '+222 45 25 30 50',
        'type_institution': 'ADMINISTRATION',
        'ville': 'Nouakchott',
        'pays': 'Mauritanie',
    }
)
print(f"✓ {inst2.nom}")

# Créer les horaires par défaut (créneaux réservables par les clients)
print("\nCréation des horaires...")
for institution in (inst1, inst2):
    for jour in range(7):
        debut, fin = (time(8, 0), time(17, 0)) if jour < 5 else (time(9, 0), time(13, 0))
        HoraireOuverture.objects.update_or_create(
            institution=institution,
            jour_semaine=jour,
            defaults={
                'heure_debut': debut,
                'heure_fin': fin,
                'duree_creneau': 30,
                'actif': True,
            },
        )
print("✓ Horaires créés (lun–ven 08:00–17:00, sam–dim 09:00–13:00)")

# Créer clients
print("\nCréation des clients...")
user1, _ = Client.objects.get_or_create(
    username='jean.dupont',
    defaults={
        'email': 'jean@example.com',
        'first_name': 'Jean',
        'last_name': 'Dupont',
        'telephone': '+222 77 12 34 56',
    }
)
if _:
    user1.set_password('TestPass123!')
    user1.save()
    print(f"✓ {user1.username}")

user2, _ = Client.objects.get_or_create(
    username='marie.martin',
    defaults={
        'email': 'marie@example.com',
        'first_name': 'Marie',
        'last_name': 'Martin',
        'telephone': '+222 77 98 76 54',
    }
)
if _:
    user2.set_password('TestPass123!')
    user2.save()
    print(f"✓ {user2.username}")

# Créer rendez-vous
print("\nCréation des rendez-vous...")
today = date.today()

rdv1, _ = RendezVous.objects.get_or_create(
    client=user1,
    institution=inst1,
    date=today + timedelta(days=3),
    heure=time(9, 0),
    defaults={'motif': 'Consultation générale', 'statut': 'CONFIRME'}
)
print(f"✓ RDV créé pour {user1.username}")

rdv2, _ = RendezVous.objects.get_or_create(
    client=user2,
    institution=inst2,
    date=today + timedelta(days=2),
    heure=time(10, 0),
    defaults={'motif': 'Demande administrative', 'statut': 'EN_ATTENTE'}
)
print(f"✓ RDV créé pour {user2.username}")

print("\n✓ Données initialisées!")
print("\nComptes de test:")
print("  - jean.dupont / TestPass123!")
print("  - marie.martin / TestPass123!")

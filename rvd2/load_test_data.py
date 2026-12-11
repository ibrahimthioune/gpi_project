#!/usr/bin/env python
"""
Script de migration des données de test pour RVD Intelligent.
Crée des institutions et clients de démonstration.
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rvd.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from direction.models import Client, HoraireOuverture, Institution, RendezVous
from datetime import date, time, datetime, timedelta


def create_test_institutions():
    """Crée des institutions de test."""
    institutions_data = [
        {
            'nom': 'Hôpital Central de Nouakchott',
            'adresse': 'Rue Ibn Sina, Nouakchott',
            'email': 'contact@hopital-central.mr',
            'telephone': '+222 45 25 30 00',
            'type_institution': 'SANTE',
            'ville': 'Nouakchott',
            'code_postal': '1000',
            'pays': 'Mauritanie',
            'description': 'Principal centre hospitalier de la capitale.',
            'site_web': 'https://hopital-central.mr',
        },
        {
            'nom': 'Préfecture de Nouakchott',
            'adresse': 'Avenue Nasser, Nouakchott',
            'email': 'contact@prefecture.mr',
            'telephone': '+222 45 25 30 50',
            'type_institution': 'ADMINISTRATION',
            'ville': 'Nouakchott',
            'code_postal': '1000',
            'pays': 'Mauritanie',
            'description': 'Administration locale.',
        },
        {
            'nom': 'Université de Nouakchott Al Aasriya',
            'adresse': 'Campus universitaire, Nouakchott',
            'email': 'contact@univ-nkc.mr',
            'telephone': '+222 45 25 30 75',
            'type_institution': 'EDUCATION',
            'ville': 'Nouakchott',
            'code_postal': '1000',
            'pays': 'Mauritanie',
            'description': 'Principale université du pays.',
            'site_web': 'https://univ-nkc.mr',
        },
    ]
    
    created_institutions = []
    for inst_data in institutions_data:
        inst, created = Institution.objects.get_or_create(
            email=inst_data['email'],
            defaults=inst_data
        )
        if created:
            print(f"✓ Créé: {inst.nom}")
        else:
            print(f"✓ Existe déjà: {inst.nom}")
        created_institutions.append(inst)
    
    return created_institutions


def create_test_horaires(institutions):
    """Crée des créneaux réservables pour chaque institution de démo."""
    for institution in institutions:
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
    print(f"✓ Horaires créés pour {len(institutions)} institution(s)")


def create_test_clients():
    """Crée des clients de test."""
    clients_data = [
        {
            'username': 'jean.dupont',
            'email': 'jean.dupont@example.com',
            'password': 'TestPass123!',
            'first_name': 'Jean',
            'last_name': 'Dupont',
            'telephone': '+222 77 XX XX XX',
        },
        {
            'username': 'marie.martin',
            'email': 'marie.martin@example.com',
            'password': 'TestPass123!',
            'first_name': 'Marie',
            'last_name': 'Martin',
            'telephone': '+222 77 XX XX XX',
        },
        {
            'username': 'ahmed.ould',
            'email': 'ahmed.ould@example.com',
            'password': 'TestPass123!',
            'first_name': 'Ahmed',
            'last_name': 'Ould',
            'telephone': '+222 77 XX XX XX',
        },
    ]
    
    created_clients = []
    for client_data in clients_data:
        password = client_data.pop('password')
        client, created = Client.objects.get_or_create(
            username=client_data['username'],
            defaults=client_data
        )
        if created:
            client.set_password(password)
            client.save()
            print(f"✓ Client créé: {client.username}")
        else:
            print(f"✓ Client existe déjà: {client.username}")
        created_clients.append(client)
    
    return created_clients


def create_test_rendez_vous(clients, institutions):
    """Crée des rendez-vous de test."""
    today = date.today()
    rdvs_data = [
        {
            'client': clients[0],
            'institution': institutions[0],
            'date': today + timedelta(days=3),
            'heure': time(9, 0),
            'motif': 'Consultation générale',
            'statut': 'CONFIRME',
        },
        {
            'client': clients[0],
            'institution': institutions[0],
            'date': today + timedelta(days=7),
            'heure': time(14, 30),
            'motif': 'Suivi post-visite',
            'statut': 'EN_ATTENTE',
        },
        {
            'client': clients[1],
            'institution': institutions[1],
            'date': today + timedelta(days=2),
            'heure': time(10, 0),
            'motif': 'Demande de documents administratifs',
            'statut': 'CONFIRME',
        },
        {
            'client': clients[2],
            'institution': institutions[2],
            'date': today + timedelta(days=5),
            'heure': time(15, 0),
            'motif': 'Inscription universitaire',
            'statut': 'EN_ATTENTE',
        },
    ]
    
    for rdv_data in rdvs_data:
        rdv, created = RendezVous.objects.get_or_create(
            client=rdv_data['client'],
            institution=rdv_data['institution'],
            date=rdv_data['date'],
            heure=rdv_data['heure'],
            defaults=rdv_data
        )
        if created:
            print(f"✓ RDV créé: {rdv_data['client'].username} - {rdv_data['institution'].nom}")
        else:
            print(f"✓ RDV existe déjà")


def main():
    print("\n=== Création des données de test pour GPI ===\n")
    
    print("1. Création des institutions...")
    institutions = create_test_institutions()
    
    print("\n2. Création des horaires...")
    create_test_horaires(institutions)

    print("\n3. Création des clients...")
    clients = create_test_clients()
    
    print("\n4. Création des rendez-vous...")
    create_test_rendez_vous(clients, institutions)
    
    print("\n✓ Données de test créées avec succès!")
    print("\nComptes de test:")
    print("  - jean.dupont / TestPass123!")
    print("  - marie.martin / TestPass123!")
    print("  - ahmed.ould / TestPass123!")
    print("\nConnectez-vous sur: http://localhost:8000/compte/client/")


if __name__ == '__main__':
    main()

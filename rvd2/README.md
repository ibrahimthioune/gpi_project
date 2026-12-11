# GPI – Système de Rendez-vous Intelligent

## Vue d'ensemble

GPI est une application Django complète de gestion de rendez-vous permettant aux clients de prendre, modifier et annuler des rendez-vous avec des institutions (hôpitaux, administrations, etc.). Le système est doté d'un tableau de bord intuitif, d'une interface administrateur enrichie et de notifications.

## Architecture

### Structure du Projet

```
rvd/
├── compte/              # App authentification/inscription clients
│   ├── views.py        # Vues login/register/logout
│   ├── form.py         # Formulaires d'authentification
│   ├── models.py       
│   └── urls.py         
├── direction/          # App gestion des rendez-vous
│   ├── models.py       # Models: Client, Institution, RendezVous
│   ├── views.py        # Vues CRUD rendez-vous
│   ├── form.py         # Formulaires création/édition RDV
│   ├── admin.py        # Interface admin enrichie
│   ├── backends.py     # Backend authentification personnalisé
│   ├── email_utils.py  # Utilities emails/notifications
│   ├── tests.py        # Suite de tests unitaires
│   └── urls.py         
├── templates/          # Templates HTML
│   ├── direction/
│   │   ├── dashboard_client.html
│   │   └── rdv_from.html
│   └── compte/
├── static/             # CSS, JS, images
├── db.sqlite3          # Base de données SQLite
├── manage.py           
└── rvd/
    ├── settings.py     # Configuration Django
    ├── urls.py         # Routage principal
    ├── wsgi.py
    └── asgi.py
```

## Installation & Configuration

### Prérequis

- Python 3.10+
- pip ou conda
- Virtualenv recommandé

### Setup Initial

1. **Activer l'environnement virtuel:**
```bash
gpienv\Scripts\activate  # Windows
source gpienv/bin/activate  # Linux/Mac
```

2. **Installer les dépendances:**
```bash
pip install -r requirements.txt
```

3. **Configurer les variables d'environnement:**
```bash
cp .env.example .env
# Éditer .env avec vos paramètres
```

4. **Appliquer les migrations:**
```bash
python manage.py migrate
```

5. **Créer un superutilisateur:**
```bash
python manage.py createsuperuser
```

6. **Lancer le serveur de développement:**
```bash
python manage.py runserver
```

L'application est alors disponible à `http://127.0.0.1:8000/`

## Utilisation

### Flux Client

1. **Inscription:** `http://localhost:8000/compte/client/` → Remplir le formulaire
2. **Connexion:** Utiliser email ou username + mot de passe
3. **Dashboard:** Voir tous les RDV, créer/modifier/annuler RDV
   - Les heures proposées sont les **créneaux réellement libres** (horaires de l'institution, RDV déjà pris, fermetures et créneaux passés exclus)
4. **Tableau de bord:**
   - Stats en temps réel (total, confirmés, en attente, annulés)
   - Graphique des rendez-vous
   - Calendrier interactif
   - Liste des prochains RDV

### Flux Institution

1. **Inscription:** `http://localhost:8000/compte/institution/` (compte client requis)
2. **Mes horaires:** `http://localhost:8000/institution/horaires/` → jours ouvrés, horaires, durée des créneaux et fermetures ponctuelles
3. **Admin Panel:** `http://localhost:8000/admin/` → Gestion complète
4. **Actions groupées:** Marquer comme confirmé/en attente/annulé

### Interface Administrateur

Accès: `http://localhost:8000/admin/`

**Fonctionnalités:**
- CRUD complet pour Institutions, Clients, Rendez-vous
- Recherche et filtrage avancés
- Actions groupées (changement de statut en masse)
- Historique des modifications

## Modèles de Données

### Client
```python
- username: EmailField (unique)
- first_name, last_name
- email
- telephone
- password (hash)
- is_staff, is_active, is_superuser
- date_joined, last_login
```

### Institution
```python
- nom
- type_institution: SANTE | ADMINISTRATION | EDUCATION | SERVICES | AUTRE
- adresse, ville, code_postal, pays
- email (unique)
- telephone
- description
- site_web (optional)
```

### RendezVous
```python
- client (FK → Client)
- institution (FK → Institution)
- date
- heure
- motif
- statut: CONFIRME | EN_ATTENTE | ANNULE
- date_creation
- Contrainte : un seul RDV actif par (institution, date, heure)
  (les RDV annulés libèrent le créneau)
```

### HoraireOuverture
```python
- institution (FK → Institution)
- jour_semaine: 0 (Lundi) → 6 (Dimanche)
- heure_debut, heure_fin
- duree_creneau (minutes, défaut 30)
- actif (jour ouvert/fermé)
```

### Indisponibilite
```python
- institution (FK → Institution)
- date
- heure (facultatif : vide = journée entière bloquée)
- motif
```

## Tests

Exécuter la suite complète de tests:
```bash
python manage.py test direction.tests -v 2
```

**Tests implémentés:**
- Création/modification de modèles
- Validation de formulaires
- Authentification et permissions
- Redirection après authentification
- Affichage du dashboard

## Authentification Personnalisée

Le backend `ClientBackend` permet la connexion avec:
- Email: `user@example.com`
- Username: `username`

Configuration dans `settings.py`:
```python
AUTHENTICATION_BACKENDS = [
    'direction.backends.ClientBackend',
    'django.contrib.auth.backends.ModelBackend',
]
```

## API & Intégrations

### Endpoints Principaux

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/client/` | GET/POST | Dashboard + création RDV |
| `/client/creneaux/?institution=<id>&date=AAAA-MM-JJ` | GET | Créneaux libres (JSON, AJAX) |
| `/client/update/<id>/` | GET/POST | Modifier un RDV |
| `/client/delete/<id>/` | POST | Supprimer un RDV |
| `/compte/client/` | GET/POST | Login/Register client |
| `/compte/institution/` | GET/POST | Register institution |
| `/institution/home/<id>/` | GET | Dashboard institution |
| `/institution/horaires/` | GET/POST | Horaires et fermetures de l'institution |
| `/admin/` | GET/POST | Panel administrateur |

## Emails & Notifications

Les templates d'email sont situés dans `templates/emails/`:
- `rdv_confirmation.html` – Confirmation de création
- `rdv_reminder.html` – Rappel 24h avant
- `rdv_cancellation.html` – Notification d'annulation

Configuration SMTP requise dans `settings.py`:
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
DEFAULT_FROM_EMAIL = 'noreply@gpi.app'
```

## Déploiement

### Production

1. **Définir DEBUG=False dans .env**
2. **Configurer ALLOWED_HOSTS**
3. **Utiliser un serveur WSGI:** Gunicorn, uWSGI, etc.
4. **Base de données:** Migrer vers PostgreSQL
5. **Statiques:** Collecter avec `python manage.py collectstatic`
6. **HTTPS:** Configurer SSL/TLS

### Exemple avec Gunicorn

```bash
pip install gunicorn
gunicorn rvd.wsgi:application --bind 0.0.0.0:8000
```

## Dépannage

### Erreur: "cannot import name 'config' from 'decouple'"
Solution: Vérifier que `python-decouple` est installé (et non le paquet `decouple` en conflit)
```bash
pip uninstall decouple -y
pip install python-decouple
```

### Migrations manquantes
```bash
python manage.py makemigrations
python manage.py migrate
```

### Redirection de connexion incorrecte
Vérifier que `LOGIN_URL` est défini dans settings.py ou dans le décorateur `@login_required`

## Contributions & Maintenance

### Code Style
- PEP 8 compliance
- Type hints pour les fonctions critiques
- Docstrings en français/anglais

### Commandes Utiles
```bash
# Création de superutilisateur
python manage.py createsuperuser

# Shell interactif Django
python manage.py shell

# Vider la base de données
python manage.py flush

# Vérification du projet
python manage.py check

# Générer des données fictives
python manage.py loaddata fixtures/initial_data.json
```

## Support & Contacts

- **Documentation:** Voir ce README
- **Issues:** Créer une issue sur GitHub
- **Email:** support@gpi-app.com

## Licence

MIT License – Libre d'utilisation à titre commercial/personnel

---

**Version actuelle:** 1.0.0 (Juin 2026)

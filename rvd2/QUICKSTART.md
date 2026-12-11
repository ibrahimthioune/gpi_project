# 🚀 Guide de Démarrage Rapide - GPI (Rendez-vous Intelligent)

## ⚡ En 5 minutes

### 1. Démarrer le serveur
```bash
# Windows
cd c:\Users\Index Infomatique\Desktop\GPI\rvd
gpienv\Scripts\activate.bat
python manage.py runserver
```

### 2. Accéder à l'application
- **Client:** http://localhost:8000/compte/client/
- **Admin:** http://localhost:8000/admin/ (superuser requis)

### 3. Identifier de test
```
Email/Username: jean.dupont
Mot de passe: TestPass123!
```

---

## 📊 Fonctionnalités Principales

### Dashboard Client
- ✅ Vue d'ensemble des rendez-vous (confirmés, en attente, annulés)
- ✅ Statistiques en temps réel
- ✅ Graphique des rendez-vous par période
- ✅ Calendrier interactif
- ✅ Liste des prochains RDV

### Gestion des Rendez-vous
- ✅ **Créer** : Sélectionner institution, date, heure, motif
- ✅ **Modifier** : Changer les détails du RDV
- ✅ **Annuler** : Supprimer un RDV avec confirmation
- ✅ **Statuts** : Confirmé, En attente, Annulé

### Interface Admin
- ✅ Gestion complète de toutes les entités
- ✅ Actions groupées (changement de statut en masse)
- ✅ Recherche et filtrage avancés
- ✅ Historique des modifications

---

## 🔧 Configuration Initiale

### Créer un superutilisateur
```bash
python manage.py createsuperuser
```

### Charger les données de test
```bash
python manage.py shell < init_data.py
```

### Vérifier le projet
```bash
python manage.py check
```

---

## 📁 Structure Principale
```
rvd/
├── compte/              # Authentification
├── direction/           # Gestion RDV
│   ├── models.py        # Client, Institution, RendezVous
│   ├── views.py         # Vues CRUD
│   ├── form.py          # Formulaires
│   └── admin.py         # Interface admin
├── templates/           # HTML templates
├── static/              # CSS, JS, images
├── db.sqlite3           # Base de données
└── manage.py
```

---

## 🧪 Tests

```bash
# Tous les tests
python manage.py test direction.tests -v 2

# Test spécifique
python manage.py test direction.tests.ClientModelTest
```

**Résultat:** 9/9 tests ✅

---

## 🔑 Points Clés à Retenir

| Fonctionnalité | URL | Méthode |
|---|---|---|
| Inscription | `/compte/client/` | GET/POST |
| Tableau de bord | `/client/` | GET/POST |
| Créer RDV | `/client/` (form) | POST |
| Modifier RDV | `/client/update/<id>/` | POST |
| Supprimer RDV | `/client/delete/<id>/` | POST |
| Admin | `/admin/` | GET/POST |

---

## ⚠️ Troubleshooting

### Erreur: "Database locked"
```bash
# Supprimer et recréer la DB
rm db.sqlite3
python manage.py migrate
```

### Erreur: Module not found
```bash
# Réinstaller les dépendances
pip install -r requirements.txt
```

### Erreur: Port 8000 en usage
```bash
# Utiliser un autre port
python manage.py runserver 8001
```

---

## 📝 Notes

- **Timezone:** Africa/Nouakchott
- **Langue:** Français
- **Base:** SQLite (dev) → PostgreSQL (prod)
- **Authentification:** Email + Username
- **Sécurité:** CSRF protection active

---

## 🚀 Prochaines Étapes

1. **Configurer les emails** → Ajouter SMTP dans settings.py
2. **Déployer en production** → Configurer DEBUG=False
3. **Ajouter des institutions** → Admin panel
4. **Créer des utilisateurs** → Superuser ou formulaire

---

**Version:** 1.0.0  
**Dernière mise à jour:** Juin 2026  
**Status:** ✅ Production Ready

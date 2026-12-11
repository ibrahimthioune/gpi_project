## 🌐 Accès aux Dashboards - GPI (Rendez-vous Intelligent)

### 📍 URLs Principales

#### 1. **Dashboard Client** (Utilisateurs)
```
http://localhost:8000/client/
```
- **Accessible par:** Clients authentifiés
- **Affiche:** Tous les rendez-vous de l'utilisateur
- **Fonctionnalités:**
  - 📊 Statistiques (total, confirmés, en attente, annulés)
  - ➕ Créer nouveau RDV (modal)
  - ✏️ Modifier RDV
  - 🗑️ Annuler RDV
  - 📋 Voir tous les RDV

---

#### 2. **Dashboard Admin** (Administrateurs)
```
http://localhost:8000/client/admin/
```
- **Accessible par:** Administrateurs authentifiés
- **Affiche:** Vue d'ensemble du système
- **Onglets:**
  - 📊 **Dashboard:** Statistiques globales (4 cartes)
  - 🏥 **Institutions:** Liste de toutes les institutions
  - 📅 **Rendez-vous:** Tous les rendez-vous du système

---

#### 3. **Panel Admin Django** (Gestion complète)
```
http://localhost:8000/admin/
```
- **Accessible par:** Superutilisateurs
- **Fonctionnalités:**
  - ✏️ Modifier/Créer entités
  - 🔄 Actions groupées (changement statut en masse)
  - 🔍 Recherche avancée
  - 🏷️ Filtrage par statut, date, institution
  - 📊 Statistiques complètes

---

#### 4. **Authentification**

**Login Client/Admin:**
```
http://localhost:8000/compte/
```

**Logout:**
- Lien dans le sidebar
- Redirige vers accueil

---

## 👤 Comptes de Test

### Pour tester les dashboards:

1. **Client Test**
   - Username: `jean.dupont`
   - Password: `TestPass123!`
   - Email: `jean.dupont@example.com`

2. **Superuser (Admin)**
   - Username: `admin`
   - Password: `admin`
   - Créé via: `python manage.py createsuperuser`

---

## 🗺️ Architecture du Projet

```
GPI/
├── rvd/                          # Django project root
│   ├── manage.py
│   ├── db.sqlite3                # Base de données
│   ├── direction/
│   │   ├── templates/direction/
│   │   │   ├── dashboard_client.html    ✅ Client dashboard
│   │   │   ├── dashboard_admin.html     ✅ Admin dashboard
│   │   │   └── update_rdv.html          ✅ Modification RDV
│   │   ├── views.py              # Vues Django
│   │   ├── urls.py               # Routes
│   │   ├── models.py             # Models (Client, Institution, RendezVous)
│   │   ├── form.py               # Formulaires
│   │   ├── admin.py              # Configuration admin
│   │   └── tests.py              # Tests unitaires (9/9 ✅)
│   ├── compte/                   # App authentification
│   │   ├── views.py
│   │   ├── form.py
│   │   └── templates/
│   └── rvd/
│       └── settings.py           # Configuration (FR, timezone, auth)
├── gpienv/                       # Virtual environment
└── DASHBOARDS_FIXES.md           # Documentation des corrections

```

---

## 🚀 Démarrage Rapide

### 1. **Lancer le serveur**
```bash
cd C:\Users\Index Infomatique\Desktop\GPI\rvd
python manage.py runserver
```

### 2. **Accéder au dashboard client**
```
http://localhost:8000/client/
```

### 3. **Accéder au dashboard admin**
```
http://localhost:8000/client/admin/
```

### 4. **Se connecter à l'admin Django**
```
http://localhost:8000/admin/
```

---

## 🔧 Fonctionnalités par Dashboard

### Dashboard Client
| Fonctionnalité | Status |
|---|---|
| Voir mes RDV | ✅ |
| Filtrer par statut | ✅ |
| Créer RDV (modal) | ✅ |
| Modifier RDV | ✅ |
| Annuler RDV | ✅ |
| Statistiques | ✅ |
| Responsive mobile | ✅ |

### Dashboard Admin
| Fonctionnalité | Status |
|---|---|
| Vue globale système | ✅ |
| Lister institutions | ✅ |
| Lister clients | ✅ |
| Lister RDV | ✅ |
| Filtrer par onglet | ✅ |
| Responsive mobile | ✅ |
| Accès admin complet | ✅ |

---

## 📊 Données de Test

Créées automatiquement au démarrage:
- ✅ 1 Institution (CHN - Centre Hospitalier Nouakchott)
- ✅ 2 Clients (jean.dupont, marie.martin)
- ✅ 1 Rendez-vous (existant)

Pour charger plus de données:
```bash
python manage.py shell < init_data.py
```

---

## 🔐 Sécurité

✅ **Authentification:**
- Décorateur `@login_required` sur les vues
- Backend personnalisé (email ou username)
- Mots de passe hachés avec PBKDF2

✅ **Protection CSRF:**
- Tokens sur tous les formulaires
- Middleware CSRF activé

✅ **Permissions:**
- Admin panel protégé (superuser only)
- Clients ne voient que leurs RDV
- Admins voient tous les RDV

---

## ❓ Problèmes Courants

### "Page not found 404"
- Vérifier que le serveur s'exécute: `python manage.py runserver`
- Vérifier l'URL exacte (minuscules important)

### "Erreur d'authentification"
- Vérifier les credentials dans `.env`
- Ou utiliser le compte de test: `jean.dupont` / `TestPass123!`

### "Formulaire non validé"
- Vérifier que le CSRF token est présent
- Vérifier les champs obligatoires (*) sont remplis

### "Crash du serveur"
- Lancer `python manage.py check`
- Vérifier les logs sur le terminal

---

## 📞 Support & Documentation

- **README.md** - Vue d'ensemble complète
- **QUICKSTART.md** - Guide 5 minutes
- **DEPLOYMENT.md** - Déploiement production
- **DASHBOARDS_FIXES.md** - Modifications dashboards
- **COMPLETION_SUMMARY.md** - Résumé des travaux

---

**Status:** ✅ **SYSTEM FULLY OPERATIONAL**
**Tests:** 9/9 passing
**Server:** Running at http://localhost:8000/

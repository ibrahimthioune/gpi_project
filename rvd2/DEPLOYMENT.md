# Configuration de Production pour GPI

Cette liste énumère les paramètres de sécurité recommandés pour le déploiement en production.

## Avant le déploiement

### 1. Variables d'environnement (.env)
```
SECRET_KEY=your-very-secure-random-key-here-min-50-chars
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com,127.0.0.1
```

### 2. Settings.py Production
```python
# Dans rvd/settings.py
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000  # 1 an
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_BROWSER_XSS_FILTER = True
    X_FRAME_OPTIONS = 'DENY'
    SECURE_CONTENT_SECURITY_POLICY = {
        'default-src': ("'self'",),
        'script-src': ("'self'", "'unsafe-inline'"),
        'style-src': ("'self'", "'unsafe-inline'"),
    }
```

### 3. Base de données
- Migrer de SQLite → PostgreSQL ou MySQL
```bash
# Installer le driver PostgreSQL
pip install psycopg2-binary

# Settings.py
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'gpi_db',
        'USER': 'gpi_user',
        'PASSWORD': 'secure-password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### 4. Email (SMTP)
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD')
DEFAULT_FROM_EMAIL = 'noreply@yourdomain.com'
```

### 5. Serveur Web
```bash
# Installer Gunicorn
pip install gunicorn

# Lancer l'app
gunicorn rvd.wsgi:application --bind 0.0.0.0:8000 --workers 4

# Ou avec systemd (voir guide déploiement)
```

### 6. Certificat SSL
```bash
# Let's Encrypt + certbot
sudo apt install certbot python3-certbot-nginx
sudo certbot certonly --standalone -d yourdomain.com
```

### 7. Reverse Proxy (Nginx)
```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;
    
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /static/ {
        alias /path/to/rvd/staticfiles/;
    }
}
```

### 8. Collecte des statiques
```bash
python manage.py collectstatic --noinput
```

### 9. Logs et monitoring
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': '/var/log/django/error.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'ERROR',
            'propagate': True,
        },
    },
}
```

## Checklist avant le go-live

- [ ] DEBUG = False
- [ ] SECRET_KEY changée et sécurisée
- [ ] ALLOWED_HOSTS configurés
- [ ] HTTPS/SSL activé
- [ ] Base de données PostgreSQL/MySQL
- [ ] SMTP configuré
- [ ] Backups automatiques en place
- [ ] Monitoring & alertes configurés
- [ ] Tests de charge exécutés
- [ ] Tests de sécurité (OWASP, SQL injection, XSS)
- [ ] Logs centralisés
- [ ] CI/CD pipeline en place

## Ressources

- [Django Deployment Checklist](https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/)
- [Security Headers](https://securityheaders.com/)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)

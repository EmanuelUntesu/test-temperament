import os
from pathlib import Path
from django.utils.translation import gettext_lazy as _
from dotenv import load_dotenv

# Charger les variables d'environnement depuis le fichier .env
load_dotenv()

# --- CHEMINS DE BASE ---
BASE_DIR = Path(__file__).resolve().parent.parent
LOCALE_PATHS = [BASE_DIR / 'locale']

# --- SÉCURITÉ ---
# Lecture de la clé secrète. Ne JAMAIS l'exposer sur GitHub.
SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-default-change-me-in-production')

# DEBUG est False par défaut en production.
DEBUG = os.getenv('DEBUG', 'False') == 'True'

# Liste des hôtes autorisés (IP du NAS, domaine, etc.)
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', '127.0.0.1,localhost').split(',')

# --- APPLICATIONS ---
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'quizz', # Ton application
]

# --- MIDDLEWARE ---
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware', # Pour servir les fichiers statiques sans DEBUG
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',  
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# --- TEMPLATES ---
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.i18n',
            ],
        },
    },
]

# --- BASE DE DONNÉES ---
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# --- VALIDATION DES MOTS DE PASSE ---
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# --- REDIRECTIONS AUTHENTIFICATION ---
LOGIN_REDIRECT_URL = '/quizz/rezultate/'
LOGOUT_REDIRECT_URL = '/accounts/login/'

# --- INTERNATIONALISATION ---
LANGUAGE_CODE = 'ro'  
LANGUAGES = [
    ('ro', _('Română')),
    ('fr', _('Français')),
]

USE_I18N = True
USE_TZ = True
LANGUAGE_COOKIE_NAME = 'django_language'

# --- FICHIERS STATIQUES (WhiteNoise) ---
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
# Utilise WhiteNoise pour la compression et le cache des fichiers statiques
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# --- CONFIGURATION URL ET WSGI ---
ROOT_URLCONF = 'test_temperament.urls'
WSGI_APPLICATION = 'test_temperament.wsgi.application'

# --- PARAMÈTRES DE SÉCURITÉ PROXY (Synology Reverse Proxy) ---
# Indique à Django qu'il est derrière un proxy inverse
USE_X_FORWARDED_HOST = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# --- SÉCURITÉ RENFORCÉE EN PRODUCTION ---
if not DEBUG:
    SECURE_SSL_REDIRECT = True # Redirige tout le trafic HTTP vers HTTPS
    SESSION_COOKIE_SECURE = True # Cookies de session uniquement via HTTPS
    CSRF_COOKIE_SECURE = True # Cookies CSRF uniquement via HTTPS
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY' # Empêche l'affichage dans des iframes pour éviter le clickjacking

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
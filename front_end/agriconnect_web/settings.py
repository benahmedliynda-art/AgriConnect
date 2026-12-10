import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-agriconnect-web-change-me"
DEBUG = True
ALLOWED_HOSTS = []

INSTALLED_APPS = [
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "UI_AgriConnect",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "agriconnect_web.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.messages.context_processors.messages",
                "UI_AgriConnect.context_processors.current_user",
            ],
        },
    },
]

WSGI_APPLICATION = "agriconnect_web.wsgi.application"

# Cette base ne sert qu'aux sessions : toutes les données métier
# passent par les APIs des 3 microservices.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

LANGUAGE_CODE = "fr"
TIME_ZONE = "Africa/Algiers"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Les JWT sont gardés côté serveur, dans la session.
SESSION_COOKIE_AGE = 60 * 60 * 24  # = durée de vie du refresh token (1 jour)

# URLs des microservices (branche integration-backend de Chaimaa).
# Mêmes ports que dans consul/*.json. Modifiables par variables d'environnement.
AUTH_API = os.environ.get("AUTH_API", "http://127.0.0.1:8000/api/auth")
AGRI_API = os.environ.get("AGRI_API", "http://127.0.0.1:8001/api")
RESPONSE_API = os.environ.get("RESPONSE_API", "http://127.0.0.1:8002/api")
APPOINTMENT_API = os.environ.get("APPOINTMENT_API", "http://127.0.0.1:8003/api")
NOTIFICATION_API = os.environ.get("NOTIFICATION_API", "http://127.0.0.1:8004/api")
DEMAND_API = os.environ.get("DEMAND_API", "http://127.0.0.1:8005/api")

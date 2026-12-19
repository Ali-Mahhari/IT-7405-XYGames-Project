"""
Django settings for the XY Games project.
"""

from pathlib import Path

from store.apps import OBJECT_ID

BASE_DIR = Path(__file__).resolve().parent.parent

# Development settings 
SECRET_KEY = "django-insecure-xygames-dev-key-change-me-in-production"
DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

# Applications
# The built-in admin/auth/contenttypes apps are loaded through the custom configs in store/apps.py so their models use MongoDB ObjectIds.
INSTALLED_APPS = [
    "store.apps.MongoAdminConfig",
    "store.apps.MongoAuthConfig",
    "store.apps.MongoContentTypesConfig",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django_mongodb_backend",
    "store.apps.StoreConfig",
]

# Migrations for the built-in apps are generated inside this project (they must be created with ObjectId primary keys for MongoDB).
MIGRATION_MODULES = {
    "admin": "xygames_project.mongo_migrations.admin",
    "auth": "xygames_project.mongo_migrations.auth",
    "contenttypes": "xygames_project.mongo_migrations.contenttypes",
}

DEFAULT_AUTO_FIELD = OBJECT_ID

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "xygames_project.urls"

# Templates (Django Template Language). Project-level templates live in XYGames/templates. The cart context processor adds the cart count to every page so the navbar can show it.
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "store.context_processors.cart_count",
            ],
        },
    },
]

WSGI_APPLICATION = "xygames_project.wsgi.application"

# Database: MongoDB through django-mongodb-backend
DATABASES = {
    "default": {
        "ENGINE": "django_mongodb_backend",
        "HOST": "mongodb://localhost:27017/",
        "NAME": "xygames_db",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Login / logout redirects
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "home"

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Bahrain"
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Bootstrap). Bootstrap is stored locally in static/vendor so the site works without an internet connection.
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

# Map Django message levels to Bootstrap alert colours
from django.contrib.messages import constants as message_constants  # noqa: E402

MESSAGE_TAGS = {message_constants.ERROR: "danger"}

# Currency symbol shown next to prices in the templates
CURRENCY_SYMBOL = "BD"
import os, random, string
from pathlib import Path
from dotenv import load_dotenv
from django.utils import timezone
from cryptography.fernet import Fernet

load_dotenv()  # take environment variables from .env.

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent
baseName = os.path.basename(BASE_DIR)

if baseName == "certification.bscic.com":
    PRODUCTION = True
    DEBUG = False
    BASE_URL = 'https://certification.bscic.com/'
else:
    PRODUCTION = False
    DEBUG = True
    BASE_URL = 'http://127.0.0.1:8000/'

# 🌍 Global mapping of ISO standards to codes
GLOBAL_STANDARDS = [
    {"name": "ISO 9001:2015", "code": "QMS"},
    {"name": "ISO 14001:2015", "code": "EMS"},
    {"name": "ISO 50001:2018", "code": "ENMS"},
    {"name": "ISO 45001:2018", "code": "OHSMS"},
    {"name": "ISO 22000:2018", "code": "FSMS"},
    {"name": "ISO/IEC 27001:2022", "code": "ISMS"},
    {"name": "ISO 22301:2019", "code": "BCMS"},
    {"name": "ISO 13485:2016", "code": "MDQMS"},
    {"name": "ISO 42001:2023", "code": "AIMS"},
    {"name": "ISO 20000-1:2018", "code": "IT_SMS"},
    {"name": "ISO 27701:2019", "code": "PIMS"},
    {"name": "FSSAI", "code": "FSSAI"},
    {"name": "CE-MARKING", "code": "CE_MARKING"},
    {"name": "CERT-IN", "code": "CERTIN"},
    {"name": "MDR", "code": "MDR"},
]

SECRET_KEY = '746accd7-e928-4c51-939d-97f15ba2ac12'
if not SECRET_KEY:
    SECRET_KEY = ''.join(random.choice(string.ascii_lowercase) for i in range(32))

SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
CSRF_COOKIE_SAMESITE = 'Lax'
CSRF_TRUSTED_ORIGINS = ['http://4.213.163.51:8080', 'https://certification.bscic.com']
SESSION_ENGINE = 'django.contrib.sessions.backends.db'

# HOSTs List
ALLOWED_HOSTS = ['*']

RENDER_EXTERNAL_HOSTNAME = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

AUTH_KEY = "746accd7-e928-4c51-939d-97f15ba2ac12"
# Application definition

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "corsheaders",
    # "django_browser_reload",
    "home",
    "core",
    'debug_toolbar',
]

if DEBUG:  # Only in development/local
    INSTALLED_APPS += ["django_browser_reload"]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "debug_toolbar.middleware.DebugToolbarMiddleware",
    # "django_browser_reload.middleware.BrowserReloadMiddleware",
    # "home.LoginCheckMiddleWare.LoginCheckMiddleWare"
]
JWT_SECRET = "746accd7-e928-4c51-939d-97f15ba2ac12"
JWT_ALGORITHM = "HS256"

CORS_ORIGIN_ALLOW_ALL = False
CORS_ALLOWED_ORIGINS = [
    "http://192.168.10.1:3000",
    'https://uae.bsc-icc.com',
    'https://bsc-icc.com',
    'http://localhost:3000',
]

ROOT_URLCONF = "core.urls"
X_FRAME_OPTIONS = 'SAMEORIGIN'

HOME_TEMPLATES = os.path.join(BASE_DIR, 'templates')

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [HOME_TEMPLATES],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "home.context_processors.base_url",
                "home.context_processors.global_standards_context",
            ],
        },
    },
]

WSGI_APPLICATION = "core.wsgi.application"
# SESSION_COOKIE_AGE = 900  # 15 minutes (900 seconds)
# SESSION_EXPIRE_AT_BROWSER_CLOSE = True
# SESSION_SAVE_EVERY_REQUEST = True

if PRODUCTION == True:
    # Production Database
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',
            'NAME': 'bscic_certification',
            'USER': 'bscicdbadmin',
            'PASSWORD': 'Password@123#',
            'HOST': os.environ.get('DB_HOST', 'localhost'),
            'PORT': '3306',

        }
    }
else:
    # Development Database
    DB_ENGINE = os.environ.get('DB_ENGINE', 'sqlite').strip().lower()

    if DB_ENGINE in {'mysql', 'django.db.backends.mysql'}:
        DATABASES = {
            'default': {
                'ENGINE': 'django.db.backends.mysql',
                'NAME': os.environ.get('DB_NAME', 'bscic_certificate_development'),
                'USER': os.environ.get('DB_USER', 'bscic_certificate_development'),
                'PASSWORD': os.environ.get('DB_PASSWORD', 'zn0amGwila)^'),
                'HOST': os.environ.get('DB_HOST', 'localhost'),
                'PORT': os.environ.get('DB_PORT', '3306'),
            }
        }
    else:
        DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',
            'NAME': 'bscic_new',
            'USER': 'root',
            'PASSWORD': '',
            'HOST': 'localhost',
            'PORT': '3306',

        }
    }
# Password validation
# https://docs.djangoproject.com/en/4.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

LANGUAGE_CODE = "en-in"

TIME_ZONE = "Asia/Kolkata"

USE_I18N = True

USE_TZ = False

STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

STATICFILES_DIRS = (
    os.path.join(BASE_DIR, 'static'),
    # os.path.join(BASE_DIR, 'media'),
)

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_REDIRECT_URL = '/'
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
AUTH_USER_MODEL = 'home.CustomUser'
FERNET_SECRET_KEY = 'o3Ql0HhUTfdASdtbWu36v5MyvoR26SzWGAqTTmCqvlM='

# --- KNOWLEDGE BASE & RAG SETTINGS ---
# The folder where you will store your source PDFs
# KNOWLEDGE_BASE_DIR = BASE_DIR / "knowledge_base"

# The folder where ChromaDB will store its database files
# CHROMA_DB_PATH = BASE_DIR / "chroma_db"

# --- GEMINI AI SETTINGS ---
# GEMINI_API_KEY = "AIzaSyCeB5tRg8ECsivOBTsuW0dCb0ki60oXm-Y"
# The official model name for Gemini 1.5 Flash
# GEMINI_MODEL_NAME = "gemini-2.5-flash-lite"

INTERNAL_IPS = [
    '127.0.0.1',
]
# --- AI SERVICE CONFIGURATION ---
DEFAULT_AI_SERVICE_URL = "http://4.213.163.51:8081" 
# DEFAULT_AI_SERVICE_URL = "http://127.0.0.1:8002"

AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", DEFAULT_AI_SERVICE_URL).strip().rstrip("/")

AQ_NOTIFICATION_EMAILS = [
    'aq-team@example.com',
]

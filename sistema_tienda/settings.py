# tienda_proyecto/settings.py

from pathlib import Path                          # Para rutas multiplataforma

# Directorio base del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

# SEGURIDAD
SECRET_KEY = 'tu-clave-secreta-aqui'              # ⚠️ Cambiar en producción
DEBUG = True                                       # ⚠️ False en producción
ALLOWED_HOSTS = []                                 # ['midominio.com'] en producción

# APLICACIONES INSTALADAS
INSTALLED_APPS = [
    'django.contrib.admin',                        # Panel de administración
    'django.contrib.auth',                         # Autenticación
    'django.contrib.contenttypes',                 # Framework de contenido
    'django.contrib.sessions',                     # Sesiones
    'django.contrib.messages',                     # Mensajes
    'django.contrib.staticfiles',                  # Archivos estáticos
    'tienda',                                      # ⭐ NUESTRA APP
    'crispy_forms',
    'crispy_bootstrap5'
]

# MIDDLEWARE (Capa de procesamiento)
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',  # Protección CSRF
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'sistema_tienda.urls'             # URLs principales
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5" # Permite el uso de Bootstrap 5 en crispy forms.
CRISPY_TEMPLATE_PACK = "bootstrap5" # Define Bootstrap 5 como el estilo de formulario predeterminado.

# TEMPLATES
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],                                # Carpetas adicionales
        'APP_DIRS': True,                          # Buscar en apps
        'OPTIONS': {
            'context_processors': [                # Variables globales
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# BASE DE DATOS (MySQL)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',      # Motor: MySQL
        'NAME': 'tienda_db',                       # Nombre de la BD
        'USER': 'root',                            # Usuario MySQL
        'PASSWORD': '123456',                 # ⚠️ Cambiar esto
        'HOST': '127.0.0.1',                       # localhost
        'PORT': '3306',                            # Puerto MySQL
        'OPTIONS': {
            'charset': 'utf8mb4',                  # UTF-8 completo
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

# INTERNACIONALIZACIÓN
LANGUAGE_CODE = 'es-mx'                            # Español México
TIME_ZONE = 'America/Hermosillo'                   # Zona horaria
USE_I18N = True                                    # Internacionalización
USE_TZ = True                                      # Usar zonas horarias

# ARCHIVOS ESTÁTICOS
STATIC_URL = 'static/'                             # URL: /static/
STATICFILES_DIRS = [BASE_DIR / "static"]           # Carpeta static/

# LOGIN/LOGOUT
LOGIN_URL = 'login'                                # URL de login
LOGIN_REDIRECT_URL = 'home'                        # Después de login
LOGOUT_REDIRECT_URL = 'login'                      # Después de logout

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
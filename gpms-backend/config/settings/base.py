"""
الإعدادات الأساسية - Base Settings
الإعدادات المشتركة بين جميع البيئات
"""
import os
from pathlib import Path
from decouple import config

# ═══════════════════════════════════════════════════════════════════════════════
# 📁 المسارات الأساسية - Base Paths
# ═══════════════════════════════════════════════════════════════════════════════
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# ═══════════════════════════════════════════════════════════════════════════════
# 🔧 الإعدادات الأساسية - Core Settings
# ═══════════════════════════════════════════════════════════════════════════════
ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ═══════════════════════════════════════════════════════════════════════════════
# 👤 نموذج المستخدم المخصص - Custom User Model
# ═══════════════════════════════════════════════════════════════════════════════
AUTH_USER_MODEL = 'usermanager.User'

# ═══════════════════════════════════════════════════════════════════════════════
# 🏢 مستويات الشركة/المؤسسة - Company Levels (مطلوب من OpenSoftCoreV41)
# ═══════════════════════════════════════════════════════════════════════════════
from config.levels import CompanyLevelChoices, CompanyLevel, required_map, null_map, SettingLevel
COMPANY_LEVEL_CHOICES = CompanyLevelChoices
COMPANY_LEVEL = CompanyLevel
REQUIRED_MAP = required_map
NULL_MAP = null_map
SETTING_LEVEL = SettingLevel()

# ═══════════════════════════════════════════════════════════════════════════════
# 🔄 إعدادات الهجرات - Migration Settings
# ═══════════════════════════════════════════════════════════════════════════════
MIGRATION_MODULES = {
    'auth': None,
}

# ═══════════════════════════════════════════════════════════════════════════════
# 📄 القوالب - Templates
# ═══════════════════════════════════════════════════════════════════════════════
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

# ═══════════════════════════════════════════════════════════════════════════════
# 🔐 التحقق من كلمة المرور - Password Validation
# ═══════════════════════════════════════════════════════════════════════════════
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 8}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
    {'NAME': 'OpenSoftCoreV41.usermanager.validators.UppercaseValidator'},
    {'NAME': 'OpenSoftCoreV41.usermanager.validators.LowercaseValidator'},
    {'NAME': 'OpenSoftCoreV41.usermanager.validators.DigitValidator'},
    {'NAME': 'OpenSoftCoreV41.usermanager.validators.SpecialCharacterValidator'},
    {'NAME': 'OpenSoftCoreV41.usermanager.validators.NoRepeatingCharactersValidator'},
]

# ═══════════════════════════════════════════════════════════════════════════════
# 📁 الملفات الثابتة والوسائط - Static & Media Files
# ═══════════════════════════════════════════════════════════════════════════════
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
] if (BASE_DIR / 'static').exists() else []

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# ═══════════════════════════════════════════════════════════════════════════════
# 📚 إعدادات API Documentation
# ═══════════════════════════════════════════════════════════════════════════════
API_TITLE = config('API_TITLE', default='GPMS API')
API_DESCRIPTION = config('API_DESCRIPTION', default='نظام إدارة المشاريع البحثية')
API_VERSION = config('API_VERSION', default='1.0.0')

# ═══════════════════════════════════════════════════════════════════════════════
# 🔗 الربط بالأنظمة الأخرى
# ═══════════════════════════════════════════════════════════════════════════════
IDENTITY_PROVIDER_URL = config('SMS_BACKEND_URL', default='http://localhost:8000')
UNIFIED_ID_APP_NAME = 'gpms_system'
UNIFIED_ID_SECRET_KEY = config('UNIFIED_ID_SECRET_KEY', default='change-me')
ENABLE_UNIFIED_ID_SYNC = True


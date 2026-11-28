"""
gpms/dev_ums/settings.py
إعدادات تشغيل محلية لاختبار دمج GPMS داخل نظام الجامعات (UMS) على SQLite
بدون أي تعديل على ملف .env الإنتاجي أو على أي نظام من أنظمة الجامعة الـ 12 الأخرى.

الاستخدام داخل مجلد «نظام الجامعات»:
    python manage.py migrate --settings=gpms.dev_ums.settings
    python manage.py migrate --database=screen --settings=gpms.dev_ums.settings
    python manage.py migrate --database=log --settings=gpms.dev_ums.settings
    python manage.py runserver 0.0.0.0:33366 --settings=gpms.dev_ums.settings
"""
import os
from pathlib import Path

# استخدام الهجرات المضمّنة في OpenSoftCoreV41 و gpms والمصادقة والتخزين المؤقت المحلي أثناء التشغيل على SQLite
os.environ['MIGRATIONS_SEPARATE_ENVS'] = 'False'
os.environ['DBTYPEDB'] = 'sqlite'
os.environ['DBTYPESCREEN'] = 'sqlite'
os.environ['DBTYPELOG'] = 'sqlite'
os.environ['AUTH_MODE'] = 'standard'
os.environ['CACHE_TYPE'] = 'memory'
os.environ['CHANNEL_LAYER_TYPE'] = 'memory'

from config.settings import *  # noqa: F401, F403, E402

MIGRATION_MODULES = {
    'auth': None,
}

_UMS_BASE_DIR = Path(__file__).resolve().parents[2]

DEBUG = True

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': _UMS_BASE_DIR / 'ums_local_default.sqlite3',
        'OPTIONS': {'timeout': 30},
    },
    'screen': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': _UMS_BASE_DIR / 'ums_local_screen.sqlite3',
        'OPTIONS': {'timeout': 30},
    },
    'log': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': _UMS_BASE_DIR / 'ums_local_log.sqlite3',
        'OPTIONS': {'timeout': 30},
    },
}

ROOT_URLCONF = 'gpms.dev_ums.urls'

# استخدام خادم WSGI متعدد الخيوط في التطوير المحلي على Windows لتفادي تجمد حلقة Twisted/Daphne مع SQLite
INSTALLED_APPS = [app for app in INSTALLED_APPS if app != 'daphne']
if 'testserver' not in ALLOWED_HOSTS:
    ALLOWED_HOSTS = list(ALLOWED_HOSTS) + ['testserver', 'localhost', '127.0.0.1']

# ضمان توافق CORS مع واجهة ums_system_frontend المحلية (port 5175)
CORS_ALLOW_CREDENTIALS = True
for _origin in ('http://localhost:5175', 'http://127.0.0.1:5175'):
    if _origin not in CORS_ALLOWED_ORIGINS:
        CORS_ALLOWED_ORIGINS.append(_origin)

for _hdr in (
    'accept-language',
    'x-organization-id',
    'x-organization-exid',
    'x-organization-user-id',
    'x-branch-id',
    'x-company-id',
    'x-system-id',
):
    if _hdr not in CORS_ALLOW_HEADERS:
        CORS_ALLOW_HEADERS.append(_hdr)

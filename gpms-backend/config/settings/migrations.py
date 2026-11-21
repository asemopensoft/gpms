"""
إعدادات الهجرات - Migration Settings
═══════════════════════════════════════════════════════════════════════════════
إعداد مجلدات هجرات منفصلة لكل بيئة (تطوير، اختبار، إنتاج)
═══════════════════════════════════════════════════════════════════════════════
"""
import os

from decouple import config

from config.settings import BASE_DIR

# ═══════════════════════════════════════════════════════════════════════════════
# ⚙️ إعدادات من متغيرات البيئة
# ═══════════════════════════════════════════════════════════════════════════════

# البيئة الحالية
DJANGO_ENV = config('DJANGO_ENV', default='development')

# هل نستخدم هجرات منفصلة لكل بيئة؟
MIGRATIONS_SEPARATE_ENVS = config('MIGRATIONS_SEPARATE_ENVS', default=False, cast=bool)

# ═══════════════════════════════════════════════════════════════════════════════
# 📱 جميع تطبيقات المشروع
# ═══════════════════════════════════════════════════════════════════════════════

# تطبيقات Django الأساسية
DJANGO_APPS_MIGRATIONS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
]

# تطبيقات الطرف الثالث
THIRD_PARTY_APPS_MIGRATIONS = [
    'rest_framework_simplejwt.token_blacklist',
]

# تطبيقات OpenSoftCoreV41
CORE_APPS_MIGRATIONS = [
    'OpenSoftCoreV41.screens',
    'OpenSoftCoreV41.log',
    'OpenSoftCoreV41.user_management',
    'OpenSoftCoreV41.hijri_dates',
    'OpenSoftCoreV41.common',
    'OpenSoftCoreV41.usermanager',
    'OpenSoftCoreV41.gate_sync',
    'OpenSoftCoreV41.platform_sync',
]

# تطبيقات المشروع
PROJECT_APPS_MIGRATIONS = [
    'gpms',
]

# جميع التطبيقات
ALL_APPS_MIGRATIONS = (
        DJANGO_APPS_MIGRATIONS +
        THIRD_PARTY_APPS_MIGRATIONS +
        CORE_APPS_MIGRATIONS +
        PROJECT_APPS_MIGRATIONS
)


# ═══════════════════════════════════════════════════════════════════════════════
# 🔄 بناء MIGRATION_MODULES حسب البيئة
# ═══════════════════════════════════════════════════════════════════════════════

def get_migration_modules(env: str, separate_envs: bool = False) -> dict:
    """
    إنشاء قاموس MIGRATION_MODULES
    
    Args:
        env: البيئة (development/production/testing)
        separate_envs: هل نفصل الهجرات حسب البيئة؟
    
    Returns:
        قاموس MIGRATION_MODULES
    """
    migration_modules = {
        'auth': None,
    }

    if not separate_envs:
        return migration_modules

    for app in ALL_APPS_MIGRATIONS:
        app_name = app.split('.')[-1]

        if app.startswith('django.'):
            continue
        elif app.startswith('OpenSoftCoreV41.'):
            migration_modules[app_name] = f'migrations.{env}.opensoftcore.{app_name}'
        elif '.' in app:
            migration_modules[app_name] = f'migrations.{env}.third_party.{app_name}'
        else:
            migration_modules[app_name] = f'migrations.{env}.{app_name}'

        sprit_migration_models = str(migration_modules[app_name]).split('.')
        path = os.path.join(BASE_DIR, *sprit_migration_models)
        if not os.path.exists(path):
            os.makedirs(path, exist_ok=True)
            with open(os.path.join(path, '__init__.py'), 'w', encoding='utf-8') as f:
                f.write('')

    return migration_modules


# ═══════════════════════════════════════════════════════════════════════════════
# 📋 إعدادات الهجرات الافتراضية
# ═══════════════════════════════════════════════════════════════════════════════

MIGRATION_MODULES_DEFAULT = {
    # لا نعطل أي هجرات
}

# ═══════════════════════════════════════════════════════════════════════════════
# 🎯 تحديد MIGRATION_MODULES تلقائياً من .env
# ═══════════════════════════════════════════════════════════════════════════════

if MIGRATIONS_SEPARATE_ENVS:
    MIGRATION_MODULES = get_migration_modules(DJANGO_ENV, separate_envs=True)
else:
    MIGRATION_MODULES = MIGRATION_MODULES_DEFAULT


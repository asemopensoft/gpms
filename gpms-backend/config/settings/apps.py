"""
إعدادات التطبيقات المثبتة - Installed Apps Settings
"""

# ═══════════════════════════════════════════════════════════════════════════════
# 📦 التطبيقات الأساسية - Django Core Apps
# ═══════════════════════════════════════════════════════════════════════════════
DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'daphne',  # يجب أن يكون قبل staticfiles
    'django.contrib.staticfiles',
]

# ═══════════════════════════════════════════════════════════════════════════════
# 📚 تطبيقات الطرف الثالث - Third Party Apps
# ═══════════════════════════════════════════════════════════════════════════════
THIRD_PARTY_APPS = [
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',
    'channels',
    'django_filters',
    'drf_spectacular',
]

# ═══════════════════════════════════════════════════════════════════════════════
# 🔌 تطبيقات OpenSoftCore
# ═══════════════════════════════════════════════════════════════════════════════
CORE_APPS = [
    'OpenSoftCoreV41.screens',
    'OpenSoftCoreV41.log',
    'OpenSoftCoreV41.user_management',
    'OpenSoftCoreV41.hijri_dates',
    'OpenSoftCoreV41.common',
    'OpenSoftCoreV41.usermanager',
    'OpenSoftCoreV41.gate_sync',
    'OpenSoftCoreV41.platform_sync',
    'OpenSoftCoreV41.advanced_chat',
]

# ═══════════════════════════════════════════════════════════════════════════════
# 🏢 تطبيقات المشروع - Project Apps
# ═══════════════════════════════════════════════════════════════════════════════
PROJECT_APPS = [
    'gpms',
]

# ═══════════════════════════════════════════════════════════════════════════════
# 🔗 تطبيقات UMS المشتركة (تُقرأ عبر UMSIntegrationBridge دون تهجير جداولها)
# ═══════════════════════════════════════════════════════════════════════════════
UMS_SHARED_APPS = [
    'system_management',
    'student_affairs',
    'employee_affairs',
    'academic_affairs',
]

# ═══════════════════════════════════════════════════════════════════════════════
# 📋 جميع التطبيقات المثبتة
# ═══════════════════════════════════════════════════════════════════════════════
INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + CORE_APPS + PROJECT_APPS

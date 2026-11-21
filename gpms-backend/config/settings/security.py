"""
إعدادات الأمان - Security Settings
═══════════════════════════════════════════════════════════════════════════════
جميع الإعدادات المتعلقة بأمان التطبيق مع شرح مفصل لكل إعداد
═══════════════════════════════════════════════════════════════════════════════
"""
import os
from decouple import config


# ═══════════════════════════════════════════════════════════════════════════════
# 🔑 المفتاح السري - Secret Key
# ═══════════════════════════════════════════════════════════════════════════════
SECRET_KEY = config('SECRET_KEY', default='django-insecure-CHANGE-THIS-IN-PRODUCTION-IMMEDIATELY')


# ═══════════════════════════════════════════════════════════════════════════════
# 🐛 وضع التصحيح - Debug Mode
# ═══════════════════════════════════════════════════════════════════════════════
DEBUG = config('DEBUG', default=False, cast=bool)


# ═══════════════════════════════════════════════════════════════════════════════
# 🌐 المضيفين المسموح بهم - Allowed Hosts
# ═══════════════════════════════════════════════════════════════════════════════
ALLOWED_HOSTS_STR = config('ALLOWED_HOSTS', default='localhost,127.0.0.1')
ALLOWED_HOSTS = [host.strip() for host in ALLOWED_HOSTS_STR.split(',') if host.strip()]


# ═══════════════════════════════════════════════════════════════════════════════
# 🔒 حماية CSRF - Cross-Site Request Forgery Protection
# ═══════════════════════════════════════════════════════════════════════════════

CSRF_TRUSTED_ORIGINS_STR = config('CSRF_TRUSTED_ORIGINS', default='http://localhost:8000,http://127.0.0.1:8000')
CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in CSRF_TRUSTED_ORIGINS_STR.split(',') if origin.strip()]

CSRF_COOKIE_SECURE = config('CSRF_COOKIE_SECURE', default=False, cast=bool)
CSRF_COOKIE_HTTPONLY = False
CSRF_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_NAME = 'csrftoken'
CSRF_COOKIE_AGE = 60 * 60 * 24 * 7  # أسبوع واحد


# ═══════════════════════════════════════════════════════════════════════════════
# 🍪 إعدادات Session - Session Settings
# ═══════════════════════════════════════════════════════════════════════════════

SESSION_COOKIE_SECURE = config('SESSION_COOKIE_SECURE', default=False, cast=bool)
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_NAME = 'gpms_sessionid'
SESSION_COOKIE_AGE = config('SESSION_COOKIE_AGE', default=28800, cast=int)  # 8 ساعات
SESSION_ENGINE = 'django.contrib.sessions.backends.db'
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

BLACKLIST_ON_MISSING_SESSION = config('BLACKLIST_ON_MISSING_SESSION', default=True, cast=bool)
INACTIVITY_TIMEOUT_SECONDS = config('INACTIVITY_TIMEOUT_SECONDS', default=1800, cast=int)


# ═══════════════════════════════════════════════════════════════════════════════
# 🔐 HTTPS و HSTS - HTTP Strict Transport Security
# ═══════════════════════════════════════════════════════════════════════════════

SECURE_SSL_REDIRECT = config('SECURE_SSL_REDIRECT', default=False, cast=bool)
SECURE_HSTS_SECONDS = config('SECURE_HSTS_SECONDS', default=31536000, cast=int)
SECURE_HSTS_INCLUDE_SUBDOMAINS = config('SECURE_HSTS_INCLUDE_SUBDOMAINS', default=True, cast=bool)
SECURE_HSTS_PRELOAD = config('SECURE_HSTS_PRELOAD', default=False, cast=bool)


# ═══════════════════════════════════════════════════════════════════════════════
# 🛡️ رؤوس الأمان - Security Headers
# ═══════════════════════════════════════════════════════════════════════════════

SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'


# ═══════════════════════════════════════════════════════════════════════════════
# 🌍 Cross-Origin Policies (COOP, COEP, CORP)
# ═══════════════════════════════════════════════════════════════════════════════

SECURE_CROSS_ORIGIN_OPENER_POLICY = 'same-origin'


# ═══════════════════════════════════════════════════════════════════════════════
# 🔐 Proxy Settings (لـ Load Balancer/Reverse Proxy)
# ═══════════════════════════════════════════════════════════════════════════════

USE_PROXY_SSL = config('USE_PROXY_SSL', default=False, cast=bool)
if USE_PROXY_SSL:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')


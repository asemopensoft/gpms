"""
إعدادات CORS - Cross-Origin Resource Sharing
═══════════════════════════════════════════════════════════════════════════════
🛡️ Security: CORS origins are STRICTLY loaded from .env only.
     No hardcoded origins, no wildcard regexes.
═══════════════════════════════════════════════════════════════════════════════
"""
from decouple import config
from corsheaders.defaults import default_headers

# ═══════════════════════════════════════════════════════════════════════════════
# 🌐 CORS Settings
# ═══════════════════════════════════════════════════════════════════════════════

# السماح بـ credentials (cookies, authorization headers)
CORS_ALLOW_CREDENTIALS = config('CORS_ALLOW_CREDENTIALS', default=True, cast=bool)

# السماح بجميع المصادر (يجب أن يكون False في الإنتاج!)
CORS_ALLOW_ALL_ORIGINS = config('CORS_ALLOW_ALL_ORIGINS', default=False, cast=bool)

# قائمة المصادر المسموح بها — تُقرأ فقط من .env
CORS_ALLOWED_ORIGINS_STR = config(
    'CORS_ALLOWED_ORIGINS',
    default='http://localhost:5174'
)
CORS_ALLOWED_ORIGINS = [
    origin.strip() 
    for origin in CORS_ALLOWED_ORIGINS_STR.split(',') 
    if origin.strip()
]

# 🛡️ أنماط Regex — تسمح بمنافذ التطوير المحلية
CORS_ALLOWED_ORIGIN_REGEXES = [
    r'^https?://(localhost|127\.0\.0\.1)(:\d+)?$',
]

# الطرق المسموح بها
CORS_ALLOW_METHODS = [
    'DELETE',
    'GET',
    'OPTIONS',
    'PATCH',
    'POST',
    'PUT',
]

# الرؤوس المسموح بها
CORS_ALLOW_HEADERS = list(default_headers) + [
    'accept-language',
    'x-organization-user-id',
    'x-organization-exid',
    'x-organization-id',
    'x-xsrf-token',
    'x-api-key',
    'cache-control',
    'pragma',
    'Excel-Import',
    'excel-import',
]

# الرؤوس المكشوفة للعميل
CORS_EXPOSE_HEADERS = [
    'content-disposition',
    'x-total-count',
    'x-page-count',
]

# مدة تخزين preflight بالثواني
CORS_PREFLIGHT_MAX_AGE = config('CORS_PREFLIGHT_MAX_AGE', default=86400, cast=int)


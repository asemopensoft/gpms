"""
إعدادات المزامنة - Sync Settings
"""
import logging
from decouple import config

_logger = logging.getLogger(__name__)
_IS_DEBUG = config('DEBUG', default=False, cast=bool)


def _load_sync_secret(env_var: str) -> str:
    val = config(env_var, default='').strip()
    if not val:
        if _IS_DEBUG:
            _logger.warning(
                "Sync secret %s is not set in environment; using empty dev value.",
                env_var,
            )
            return ''
        return ''
    return val


# ═══════════════════════════════════════════════════════════════════════════════
# 🔄 Platform Sync Settings
# ═══════════════════════════════════════════════════════════════════════════════

_UEP_SYNC_SECRET = _load_sync_secret('PLATFORM_SYNC_UEP_SECRET')
PLATFORM_SYNC_ALLOWED_SYSTEMS = {'uep-001': _UEP_SYNC_SECRET} if _UEP_SYNC_SECRET else {}

# SETUP FOR THIS SYSTEM (as a SENDER / Server):
PLATFORM_SYNC_SYSTEM_ID = config('PLATFORM_SYNC_SYSTEM_ID', default='gpms-001')
PLATFORM_SYNC_SECRET_KEY = _load_sync_secret('PLATFORM_SYNC_SECRET_KEY')

# Performance tuning
PLATFORM_SYNC_REQUEST_TIMEOUT = 5
PLATFORM_SYNC_MAX_RETRIES = 2
PLATFORM_SYNC_RETRY_DELAY = 0.5
PLATFORM_SYNC_TIMESTAMP_TOLERANCE = 600

# =============================================================================
# Gate Sync Settings (SYNC_*) — COMPLETELY SEPARATE, DO NOT MIX
# =============================================================================
SYNC_REMOTE_BASE_URL = config("PORTAL_BACKEND_URL", default='http://localhost:33364')
SYNC_SYSTEM_ID = config('SYNC_SYSTEM_ID', default='gpms-001')
SYNC_SECRET_KEY = _load_sync_secret('SYNC_SECRET_KEY')
FACTORIES_PATH = "sync/factories"
SYNC_IGNORED_APPS = ['gate_sync', 'screens']
SYNC_IGNORED_MODELS = []

MODELS_WITHOUT_EXTERNAL_ID = [
    "User",
    "Organization",
    "UserType",
    "Country",
    "Governorate",
    "Directorate",
    "Region",
    "CustomGroup",
    "Currency",
    "PrintReportSetting",
]

# =============================================================================
# Portal Service Sync — رابط API البوابة (عام)
# =============================================================================
PORTAL_API_URL = config("PORTAL_BACKEND_URL", default='http://localhost:33364')

PORTAL_SYNC_SYSTEM_TYPE = "university"
BATCH_SIZE = 300
SYNC_REQUEST_TIMEOUT = 1000


"""
إعدادات المزامنة - Sync Settings
"""
from decouple import config

# ═══════════════════════════════════════════════════════════════════════════════
# 🔄 Platform Sync Settings
# ═══════════════════════════════════════════════════════════════════════════════

PLATFORM_SYNC_ALLOWED_SYSTEMS = {
    'uep-001': 'b30d1f4437513f44f498d19464c5a348efda2cd4ed645d8b8be15b610c848b7f',
}

# SETUP FOR THIS SYSTEM (as a SENDER / Server):
PLATFORM_SYNC_SYSTEM_ID = "gpms-001"
PLATFORM_SYNC_SECRET_KEY = config('PLATFORM_SYNC_SECRET_KEY', default='b30d1f4437513f44f498d19464c5a348efda2cd4ed645d8b8be15b610c848b7f')

# Performance tuning
PLATFORM_SYNC_REQUEST_TIMEOUT = 5
PLATFORM_SYNC_MAX_RETRIES = 2
PLATFORM_SYNC_RETRY_DELAY = 0.5
PLATFORM_SYNC_TIMESTAMP_TOLERANCE = 600

# =============================================================================
# Gate Sync Settings (SYNC_*) — COMPLETELY SEPARATE, DO NOT MIX
# =============================================================================
SYNC_REMOTE_BASE_URL = config("PORTAL_BACKEND_URL", default='http://localhost:33364')
SYNC_SYSTEM_ID = "gpms-001"
SYNC_SECRET_KEY = config('SYNC_SECRET_KEY', default='b30d1f4437513f44f498d19464c5a348efda2cd4ed645d8b8be15b610c848b7f')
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


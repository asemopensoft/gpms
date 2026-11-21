import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.apps import apps

print("=" * 60)
print("📊 CURRENT DATABASE RECORD COUNTS")
print("=" * 60)

gpms_app = apps.get_app_config('gpms')
for model in sorted(gpms_app.get_models(), key=lambda m: m.__name__):
    try:
        count = model.objects.count()
        deleted_count = model.objects.filter(is_deleted=True).count() if hasattr(model, 'is_deleted') else 0
        print(f"  • {model.__name__:<32}: {count:>4} active (deleted: {deleted_count})")
    except Exception as e:
        print(f"  • {model.__name__:<32}: ERROR ({e})")

print("\n--- Core / Related Models ---")
from OpenSoftCoreV41.usermanager.models.User import User
from OpenSoftCoreV41.common.models.Branch import Organization
from OpenSoftCoreV41.screens.models.screen import Screen

print(f"  • User: {User.objects.count()}")
print(f"  • Organization: {Organization.objects.count()}")
print(f"  • Screen (using 'screen'): {Screen.objects.using('screen').count()}")


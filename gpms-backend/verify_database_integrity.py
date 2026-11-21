import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.apps import apps
from django.db.models import ForeignKey

print("=" * 70)
print("🔍 DATABASE INTEGRITY & ORPHAN CHECK FOR GPMS")
print("=" * 70)

gpms_app = apps.get_app_config('gpms')
models = sorted(gpms_app.get_models(), key=lambda m: m.__name__)

integrity_results = []
total_records = 0
orphan_errors = []

for model in models:
    count = model.objects.count()
    total_records += count
    
    # Check Foreign Keys for orphans
    fk_fields = [f for f in model._meta.get_fields() if isinstance(f, ForeignKey)]
    model_orphans = 0
    for fk in fk_fields:
        related_model = fk.related_model
        # If related model is in gpms
        if related_model and related_model._meta.app_label == 'gpms':
            fk_name = fk.name
            for obj in model.objects.all():
                val = getattr(obj, fk_name, None)
                val_id = getattr(obj, f"{fk_name}_id", None)
                if val_id and val is None:
                    orphan_errors.append(f"Orphan in {model.__name__} ID {obj.id}: {fk_name}_id={val_id} not in {related_model.__name__}")
                    model_orphans += 1

    integrity_results.append({
        "model": model.__name__,
        "count": count,
        "fk_count": len(fk_fields),
        "orphans": model_orphans
    })

for r in integrity_results:
    status_str = "✅ OK" if r["orphans"] == 0 else f"❌ {r['orphans']} ORPHANS"
    print(f"  • {r['model']:<32}: {r['count']:>3} records | {r['fk_count']} FKs | {status_str}")

print("\n" + "=" * 70)
print(f"Total GPMS Active Records across {len(models)} models: {total_records}")
print(f"Total Orphan Errors: {len(orphan_errors)}")
if orphan_errors:
    for err in orphan_errors:
        print("  -", err)
else:
    print("🎉 ZERO ORPHAN RECORDS FOUND. All relationships are 100% valid!")
print("=" * 70)


"""
gpms/migrations/0006_seed_gpms_user_type_screens.py
ربط أنواع المستخدمين بشاشات GPMS في جدول UserTypeScreens.
هذا مطلوب حتى يعمل CorePermission بشكل صحيح مثل باقي الأنظمة.
"""
from django.db import migrations


def seed_user_type_screens(apps, schema_editor):
    Screen = apps.get_model('screens', 'Screen')
    UserTypeScreens = apps.get_model('screens', 'UserTypeScreens')

    # جلب شاشات GPMS فقط
    gpms_screens = Screen.objects.filter(
        fk_default_system__name_en='GPMS'
    ).exclude(view__isnull=True).exclude(view='')

    # أنواع المستخدمين: 1=public, 2=student, 3=employee, 4=guardian, 5=teacher
    user_type_ids = [1, 2, 3, 4, 5]

    created_count = 0
    for screen in gpms_screens:
        for ut_id in user_type_ids:
            _, created = UserTypeScreens.objects.get_or_create(
                user_type_id=ut_id,
                fk_screen=screen,
            )
            if created:
                created_count += 1

    print(f"  Created {created_count} UserTypeScreens for {gpms_screens.count()} GPMS screens.")


def remove_user_type_screens(apps, schema_editor):
    Screen = apps.get_model('screens', 'Screen')
    UserTypeScreens = apps.get_model('screens', 'UserTypeScreens')

    gpms_screens = Screen.objects.filter(fk_default_system__name_en='GPMS')
    deleted_count, _ = UserTypeScreens.objects.filter(fk_screen__in=gpms_screens).delete()
    print(f"  Removed {deleted_count} UserTypeScreens for GPMS screens.")


class Migration(migrations.Migration):

    dependencies = [
        ('gpms', '0005_seed_gpms_groups'),
    ]

    operations = [
        migrations.RunPython(seed_user_type_screens, remove_user_type_screens),
    ]


"""
gpms/migrations/0007_seed_gpms_dashboard_screens.py
إضافة شاشتي Dashboard و UMS Lookups كشاشات GPMS حتى يعمل CorePermission عليهما.
"""
from django.db import migrations


# IDs تبدأ بعد آخر شاشة (80) وآخر ScreenPermission (585)
DASHBOARD_SCREEN_ID   = 81
DASHBOARD_SP_VIEW     = 586  # VIEW=1
DASHBOARD_SP_DETAIL   = 587  # DETAIL=4

UMS_LOOKUP_SCREEN_ID  = 82
UMS_LOOKUP_SP_VIEW    = 588  # VIEW=1

GPMS_SYSTEM_ID = 3


def seed_dashboard_screens(apps, schema_editor):
    System = apps.get_model('screens', 'System')
    Screen = apps.get_model('screens', 'Screen')
    ScreenPermission = apps.get_model('screens', 'ScreenPermission')
    GroupScreenPermission = apps.get_model('screens', 'GroupScreenPermission')
    UserTypeScreens = apps.get_model('screens', 'UserTypeScreens')
    CustomGroup = apps.get_model('usermanager', 'CustomGroup')

    gpms_system = (
        System.objects.filter(name_en='GPMS').first()
        or System.objects.filter(id=GPMS_SYSTEM_ID).first()
        or System.objects.first()
    )
    if not gpms_system:
        return

    COMMON = {
        'is_active':            True,
        'is_deleted':           False,
        'screen_type':          1,
        'type_of_main_system':  'university',
        'company_level':        50,
        'for_admin':            False,
        'for_ministry':         False,
        'for_governorate':      False,
        'for_directorate':      False,
        'for_region':           False,
        'for_company':          True,
        'for_college':          True,
        'fk_default_system_id': gpms_system.id,
        'is_report':            False,
        'has_sync_push':        False,
        'has_sync_pull':        False,
    }

    # --- 1. إنشاء شاشة Dashboard عبر حقل view الفريد ---
    dashboard_screen, _ = Screen.objects.get_or_create(
        view='GPMSDashboardAPIView',
        defaults={
            **COMMON,
            'name_ar': 'لوحة التحكم',
            'name_en': 'Dashboard',
            'order_in_default_system': 0,
        }
    )

    # ScreenPermissions للـ Dashboard
    sp_dashboard_view, _ = ScreenPermission.objects.get_or_create(
        fk_screen=dashboard_screen,
        operation_type=1,
    )
    sp_dashboard_detail, _ = ScreenPermission.objects.get_or_create(
        fk_screen=dashboard_screen,
        operation_type=4,
    )

    # --- 2. إنشاء شاشة UMS Lookups عبر حقل view الفريد ---
    ums_screen, _ = Screen.objects.get_or_create(
        view='UMSLookupsAPIView',
        defaults={
            **COMMON,
            'name_ar': 'بيانات UMS المرجعية',
            'name_en': 'UMS Lookups',
            'order_in_default_system': 0,
        }
    )

    sp_ums_view, _ = ScreenPermission.objects.get_or_create(
        fk_screen=ums_screen,
        operation_type=1,
    )

    # --- 3. ربط جميع مجموعات GPMS بالشاشتين ---
    gpms_groups = CustomGroup.objects.filter(name_en__startswith='GPMS')
    all_new_sps = [sp_dashboard_view, sp_dashboard_detail, sp_ums_view]

    gsp_created = 0
    for group in gpms_groups:
        for sp in all_new_sps:
            _, created = GroupScreenPermission.objects.get_or_create(
                group_id=group.id,
                fk_screen_permission=sp,
                defaults={'is_related': False},
            )
            if created:
                gsp_created += 1

    # --- 4. UserTypeScreens للشاشتين الجديدتين ---
    user_type_ids = [1, 2, 3, 4, 5]
    uts_created = 0
    for screen in [dashboard_screen, ums_screen]:
        for ut_id in user_type_ids:
            _, created = UserTypeScreens.objects.get_or_create(
                user_type_id=ut_id,
                fk_screen=screen,
            )
            if created:
                uts_created += 1

    print(f"  Dashboard screen created/found: {dashboard_screen.id}")
    print(f"  UMS Lookups screen created/found: {ums_screen.id}")
    print(f"  GroupScreenPermissions added: {gsp_created}")
    print(f"  UserTypeScreens added: {uts_created}")


def remove_dashboard_screens(apps, schema_editor):
    Screen = apps.get_model('screens', 'Screen')
    Screen.objects.filter(view__in=['GPMSDashboardAPIView', 'UMSLookupsAPIView']).delete()
    print("  Removed Dashboard and UMS Lookups screens.")


class Migration(migrations.Migration):

    dependencies = [
        ('gpms', '0006_seed_gpms_user_type_screens'),
    ]

    operations = [
        migrations.RunPython(seed_dashboard_screens, remove_dashboard_screens),
    ]

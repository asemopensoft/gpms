"""
gpms/migrations/0008_seed_gpms_groups_sidebar_screen.py
إضافة شاشة «مجموعات وصلاحيات المستخدمين» إلى قائمة GPMS الجانبية
(بجانب إدارة المستخدمين وأنواع المستخدمين تحت إعدادات المنظومة والتدقيق)،
وربط صلاحيات شاشات إدارة المستخدمين والمجموعات بمجموعة مديري GPMS.
"""
from django.db import migrations


def seed_groups_sidebar_screen(apps, schema_editor):
    Screen = apps.get_model('screens', 'Screen')
    ScreenPermission = apps.get_model('screens', 'ScreenPermission')
    GroupScreenPermission = apps.get_model('screens', 'GroupScreenPermission')
    UserTypeScreens = apps.get_model('screens', 'UserTypeScreens')
    CustomGroup = apps.get_model('usermanager', 'CustomGroup')

    # التأكد من وجود الشاشة الأب (إعدادات المنظومة والتدقيق) عبر المسار دون الاعتماد على id ثابت
    parent_screen = (
        Screen.objects.filter(route='gpms-settings-group', is_deleted=False).first()
        or Screen.objects.filter(name_en='Settings & Content', is_deleted=False).first()
    )
    if not parent_screen:
        return

    # 1. إنشاء شاشة «مجموعات وصلاحيات المستخدمين» في القائمة الجانبية لـ GPMS
    groups_screen, created = Screen.objects.get_or_create(
        route='gpms-groups',
        defaults={
            'name_ar': 'مجموعات وصلاحيات المستخدمين',
            'name_en': 'User Groups & Permissions',
            'fk_default_system_id': parent_screen.fk_default_system_id,
            'fk_parent_screen': parent_screen,
            'path': 'gpms/groups',
            'component': 'GroupsUserView',
            'icon': 'mdi-shield-account-outline',
            'screen_type': 1,
            'order_in_default_system': 1,
            'company_level': 50,
            'type_of_main_system': 'access-login-role-university-management-system',
            'for_admin': True,
            'for_ministry': False,
            'for_governorate': False,
            'for_directorate': False,
            'for_region': False,
            'for_company': True,
            'for_college': True,
            'is_active': True,
            'is_deleted': False,
            'is_report': False,
            'has_sync_push': False,
            'has_sync_pull': False,
        }
    )

    # 2. ربط UserTypeScreens للمديرين/الموظفين (1=public, 3=employee, 5=teacher) عبر المسار فقط
    user_mgmt_screens = list(Screen.objects.filter(
        route__in=['gpms-groups', 'gpms-users', 'gpms-user-types'],
        fk_default_system_id=parent_screen.fk_default_system_id,
        is_deleted=False,
    ))

    for sc in user_mgmt_screens:
        for ut_id in [1, 3, 5]:
            UserTypeScreens.objects.get_or_create(
                user_type_id=ut_id,
                fk_screen=sc,
            )

    # 3. إنشاء ScreenPermissions وربطها بمجموعة GPMS Administrators فقط
    admin_group = CustomGroup.objects.filter(name_en='GPMS Administrators').first()
    ops = [1, 2, 3, 4, 6, 10]
    for sc in user_mgmt_screens:
        for op in ops:
            sp, _ = ScreenPermission.objects.get_or_create(
                fk_screen=sc,
                operation_type=op,
            )
            if admin_group:
                GroupScreenPermission.objects.get_or_create(
                    group_id=admin_group.id,
                    fk_screen_permission=sp,
                    defaults={'is_related': False},
                )

    print(f"  {'Created' if created else 'Found'} sidebar screen: {groups_screen.name_ar} (id={groups_screen.id})")


def remove_groups_sidebar_screen(apps, schema_editor):
    Screen = apps.get_model('screens', 'Screen')
    Screen.objects.filter(route='gpms-groups').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('gpms', '0007_seed_gpms_dashboard_screens'),
    ]

    operations = [
        migrations.RunPython(seed_groups_sidebar_screen, remove_groups_sidebar_screen),
    ]

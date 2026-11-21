import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from OpenSoftCoreV41.screens.models.system import System, CompanySystem
from OpenSoftCoreV41.screens.models.screen import Screen, UserTypeScreens

print("Seeding 'إدارة المستخدمين' (User Management System)...")

# 1. Create or update System 2: إدارة المستخدمين
user_sys, created = System.objects.using('screen').get_or_create(
    id=2,
    defaults={
        'name_ar': 'إدارة المستخدمين',
        'name_en': 'User Management',
        'description': 'التحكم في مستويات الوصول، أمن البيانات، وتدقيق سجلات النظام',
        'is_main': False,
        'icon': 'mdi-account-cog-outline',
        'for_admin': True,
        'for_ministry': True,
        'for_governorate': True,
        'for_directorate': True,
        'for_region': True,
        'for_company': True,
        'for_college': True,
        'order': 12,
    }
)
if not created:
    user_sys.name_ar = 'إدارة المستخدمين'
    user_sys.name_en = 'User Management'
    user_sys.icon = 'mdi-account-cog-outline'
    user_sys.for_admin = True
    user_sys.for_company = True
    user_sys.for_college = True
    user_sys.save(using='screen')

print(f"System: {user_sys.name_ar} (id={user_sys.id})")

# Link company systems for organizations 1, 2, 3
for org_id in [1, 2, 3]:
    CompanySystem.objects.using('screen').get_or_create(
        company_id=org_id,
        fk_system_id=user_sys.id,
        defaults={'order': 12}
    )

# 2. Screens for User Management System (System ID = 2)
user_sys_screens = [
    {
        "name_ar": "المستخدمين",
        "name_en": "Users",
        "route": "users",
        "path": "users",
        "component": "UserView",
        "back_end_link": "user-manager/users/",
        "icon": "mdi-account-multiple-outline",
        "screen_type": 1,
        "order": 1,
        "fk_system": user_sys,
        "fk_parent": None,
    },
    {
        "name_ar": "انواع المستخدمين",
        "name_en": "User Types",
        "route": "user-type",
        "path": "user-type",
        "component": "TypeUserView",
        "back_end_link": "user-manager/user-type/",
        "icon": "mdi-account-cog-outline",
        "screen_type": 1,
        "order": 2,
        "fk_system": user_sys,
        "fk_parent": None,
    },
    {
        "name_ar": "مجموعات وصلاحيات المستخدمين",
        "name_en": "User Groups & Permissions",
        "route": "groups",
        "path": "groups",
        "component": "GroupsUserView",
        "back_end_link": "user-manager/groups/",
        "icon": "mdi-shield-account-outline",
        "screen_type": 1,
        "order": 3,
        "fk_system": user_sys,
        "fk_parent": None,
    },
]

# 3. Also add user screens under GPMS System (System ID = 1) -> Group 28 (إعدادات المنظومة والتدقيق)
parent_settings_screen = Screen.objects.using('screen').filter(id=28, fk_default_system_id=1).first()
gpms_sys = System.objects.using('screen').filter(id=1).first()

if parent_settings_screen and gpms_sys:
    user_sys_screens.extend([
        {
            "name_ar": "إدارة المستخدمين",
            "name_en": "User Management",
            "route": "gpms-users",
            "path": "gpms/users",
            "component": "UserView",
            "back_end_link": "user-manager/users/",
            "icon": "mdi-account-multiple-outline",
            "screen_type": 1,
            "order": 4,
            "fk_system": gpms_sys,
            "fk_parent": parent_settings_screen,
        },
        {
            "name_ar": "أنواع المستخدمين",
            "name_en": "User Types",
            "route": "gpms-user-types",
            "path": "gpms/user-types",
            "component": "TypeUserView",
            "back_end_link": "user-manager/user-type/",
            "icon": "mdi-account-cog-outline",
            "screen_type": 1,
            "order": 5,
            "fk_system": gpms_sys,
            "fk_parent": parent_settings_screen,
        },
    ])

saved_screens = []
for sc in user_sys_screens:
    obj, _ = Screen.objects.using('screen').update_or_create(
        route=sc["route"],
        defaults={
            "name_ar": sc["name_ar"],
            "name_en": sc["name_en"],
            "path": sc["path"],
            "component": sc["component"],
            "back_end_link": sc["back_end_link"],
            "icon": sc["icon"],
            "screen_type": sc["screen_type"],
            "order_in_default_system": sc["order"],
            "fk_default_system": sc["fk_system"],
            "fk_parent_screen": sc["fk_parent"],
            "type_of_screen": 3,
            "type_of_main_system": "access-login-role-university-management-system",
            "company_level": 50,
            "is_active": True,
            "is_report": False,
            "for_admin": True,
            "for_ministry": True,
            "for_governorate": True,
            "for_directorate": True,
            "for_region": True,
            "for_company": True,
            "for_college": True,
        }
    )
    saved_screens.append(obj)
    print(f"  + Screen saved: {obj.name_ar} (id={obj.id}, route={obj.route}, system={obj.fk_default_system_id})")

# Link screens to user types (student=2, employee=3, teacher=5, etc.)
user_type_ids = [1, 2, 3, 5]
for obj in saved_screens:
    for ut_id in user_type_ids:
        UserTypeScreens.objects.using('screen').get_or_create(
            fk_screen_id=obj.id,
            user_type_id=ut_id
        )

print("User Management screens seeded successfully!")


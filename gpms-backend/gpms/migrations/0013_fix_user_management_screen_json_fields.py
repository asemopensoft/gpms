"""
gpms/migrations/0013_fix_user_management_screen_json_fields.py

إصلاح إعدادات json_fields و view لشاشات إدارة المستخدمين وأنواع المستخدمين والمجموعات
(users, gpms-users, user-type, gpms-user-types, groups, gpms-groups) والشاشات المساندة،
حتى يعمل درج الإضافة والتعديل (<fields url="users"> و <fields url="user-type">)
بشكل متوافق 100% مع OpenSoftCoreV41 وبقية أنظمة OpenSoft دون خطأ:
"لم يتم تحديد الموديل الرئيسي لهذه الشاشة."
"""
from django.db import migrations


USER_JSON_FIELDS = {
    "main_model": "User",
    "fields": [
        {"icon": "account", "name": "first_name", "group": None, "index": 1},
        {"icon": "account", "name": "last_name", "group": None, "index": 2},
        {"icon": "account-circle", "name": "username", "group": None, "index": 3},
        {"icon": "lock", "name": "password", "group": None, "index": 4},
        {"icon": "email", "name": "email", "group": None, "index": 5},
        {"icon": None, "name": "is_active", "group": None, "index": 6},
        {"icon": "account-group", "name": "groups", "group": None, "index": 7, "name_list": "Groupes"},
        {"icon": "account-box", "name": "image_user", "group": None, "index": 8},
    ],
}

USER_TYPE_JSON_FIELDS = {
    "main_model": "UserType",
    "fields": [
        {"icon": "", "name": "fk_parent_user_type", "group": None, "index": 1, "name_list": "UserTypeForManager"},
        {"icon": "abjad-arabic", "name": "name_ar", "group": None, "index": 2, "model": ""},
        {"icon": "alpha-e", "name": "name_en", "group": None, "index": 3},
        {"icon": None, "name": "description", "group": None, "index": 4},
        {"icon": None, "name": "is_active", "group": None, "index": 5},
    ],
}

GROUP_JSON_FIELDS = {
    "main_model": "CustomGroup",
    "fields": [
        {"icon": "abjad-arabic", "name": "name_ar", "group": None, "index": 1, "width": "3"},
        {"icon": "alpha-e", "name": "name_en", "group": None, "index": 2, "width": "3"},
        {"icon": None, "name": "is_active", "group": None, "index": 3, "width": "1"},
        {"icon": None, "name": "for_manager", "group": None, "index": 4, "width": "1"},
        {"icon": "layers", "name": "company_level", "group": None, "index": 5, "name_list": "CompanyLevelChoices", "width": "2"},
        {"icon": "account-convert-outline", "name": "fk_user_type", "group": None, "index": 6, "name_list": "UserTypeForManager", "width": "2"},
    ],
}

SUPPORTING_JSON_FIELDS = {
    "gpms-student-portal": {
        "main_model": "SuggestedProject",
        "fields": [{"name": "number"}, {"name": "title"}, {"name": "fk_output_type"}, {"name": "fk_track"}, {"name": "fk_difficulty"}, {"name": "fk_sector"}, {"name": "description"}],
    },
    "gpms-proposal-reviews": {
        "main_model": "ProposalReview",
        "fields": [{"name": "fk_version"}, {"name": "decision"}, {"name": "general_notes"}],
    },
    "gpms-master-roadmap-phases": {
        "main_model": "MasterRoadmapPhase",
        "fields": [{"name": "fk_template"}, {"name": "title_ar"}, {"name": "order"}],
    },
    "gpms-yearly-roadmap-phases": {
        "main_model": "YearlyRoadmapPhase",
        "fields": [{"name": "fk_roadmap"}, {"name": "title_ar"}, {"name": "order"}],
    },
    "gpms-team-progress-updates": {
        "main_model": "TeamProgressUpdate",
        "fields": [{"name": "fk_team"}, {"name": "fk_phase"}, {"name": "completion_percentage"}, {"name": "status"}],
    },
    "gpms-track-specializations": {
        "main_model": "ProjectTrackSpecialization",
        "fields": [{"name": "fk_track"}, {"name": "fk_specialization_id"}],
    },
    "gpms-faq-categories": {
        "main_model": "FAQCategory",
        "fields": [{"name": "name_ar"}, {"name": "name_en"}, {"name": "order"}],
    },
    "gpms-content-pages": {
        "main_model": "ContentPage",
        "fields": [{"name": "slug"}, {"name": "title_ar"}, {"name": "title_en"}],
    },
    "gpms-announcements": {
        "main_model": "Announcement",
        "fields": [{"name": "title_ar"}, {"name": "title_en"}, {"name": "is_active"}],
    },
    "gpms-contact-inquiries": {
        "main_model": "ContactInquiry",
        "fields": [{"name": "sender_name"}, {"name": "sender_email"}, {"name": "subject"}, {"name": "message"}],
    },
    "gpms-ecosystem-nodes": {
        "main_model": "EcosystemNode",
        "fields": [{"name": "title_ar"}, {"name": "title_en"}, {"name": "node_type"}],
    },
    "gpms-user-role-assignments": {
        "main_model": "UserRoleAssignment",
        "fields": [{"name": "fk_user_id"}, {"name": "role_code"}, {"name": "is_active"}],
    },
}


def apply_user_management_screen_json_fields(apps, schema_editor):
    Screen = apps.get_model("screens", "Screen")
    ScreenPermission = apps.get_model("screens", "ScreenPermission")
    RelatedScreenPermission = apps.get_model("screens", "RelatedScreenPermission")
    CustomGroup = apps.get_model("usermanager", "CustomGroup")

    route_configs = {
        "users": (USER_JSON_FIELDS, None, "user-manager/users/"),
        "gpms-users": (USER_JSON_FIELDS, "UserMVS", "user-manager/users/"),
        "user-type": (USER_TYPE_JSON_FIELDS, None, "user-manager/user-type/"),
        "gpms-user-types": (USER_TYPE_JSON_FIELDS, "UserTypeMVS", "user-manager/user-type/"),
        "groups": (GROUP_JSON_FIELDS, None, "user-manager/groups/"),
        "gpms-groups": (GROUP_JSON_FIELDS, "GroupMVS", "user-manager/groups/"),
    }

    for route, (jf, view_name, backend_link) in route_configs.items():
        sc = Screen.objects.filter(route=route, is_deleted=False).first()
        if sc:
            sc.json_fields = jf
            if backend_link and not sc.back_end_link:
                sc.back_end_link = backend_link
            if view_name:
                # Clear view_name from any other screen first to respect unique_view_no_deleted
                Screen.objects.filter(view=view_name).exclude(pk=sc.pk).update(view=None)
                sc.view = view_name
            sc.for_admin = True
            sc.for_company = True
            sc.for_college = True
            sc.is_active = True
            sc.save()

    for route, jf in SUPPORTING_JSON_FIELDS.items():
        sc = Screen.objects.filter(route=route, is_deleted=False).first()
        if sc and not sc.json_fields:
            sc.json_fields = jf
            sc.save()

    # Link gpms-users VIEW_SCREEN to gpms-groups and gpms-user-types (VIEW=1, SELECT=10)
    gpms_users_sc = Screen.objects.filter(route="gpms-users", is_deleted=False).first()
    if gpms_users_sc:
        parent_sp = ScreenPermission.objects.filter(fk_screen=gpms_users_sc, operation_type=1).first()
        if parent_sp:
            for child_route in ("gpms-groups", "gpms-user-types", "users", "user-type", "groups"):
                child_sc = Screen.objects.filter(route=child_route, is_deleted=False).first()
                if child_sc:
                    for op in (1, 10):
                        child_sp = ScreenPermission.objects.filter(fk_screen=child_sc, operation_type=op).first()
                        if child_sp:
                            RelatedScreenPermission.objects.get_or_create(
                                fk_screen_permission=parent_sp,
                                fk_related_permission=child_sp,
                            )

    # Ensure GPMS groups have for_manager=False so GroupsUserView editing does not require disabled company_level
    CustomGroup.objects.filter(for_manager=True, company_level__isnull=True).update(for_manager=False)


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("gpms", "0012_populate_bilingual_en_fields"),
    ]

    operations = [
        migrations.RunPython(apply_user_management_screen_json_fields, noop_reverse),
    ]

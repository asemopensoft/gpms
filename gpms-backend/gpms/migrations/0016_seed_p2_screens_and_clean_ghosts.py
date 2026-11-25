"""
gpms/migrations/0016_seed_p2_screens_and_clean_ghosts.py

هجرة بذور شاشات الموجة الثالثة (P2) وتنظيف الشاشات الشبحية وتوحيد القائمة الجانبية:
1. حذف النظام الشبحي اليتيم System(name_en='GPMS') غير النظام #1 وشاشاته الفارغة (IDs 84-91) بأمان.
2. تحويل شاشة gpms-withdrawal-requests إلى screen_type=2 (PROCESS) وتوحيد عنوان gpms-join-requests
   إلى «طلبات الانضمام والانسحاب» / «Join & Withdrawal Requests».
3. تسجيل 6 شاشات مرئية جديدة (screen_type=1) + 5 شاشات عمليات مساندة (screen_type=2 PROCESS):
   - gpms-supervision-meetings (SupervisionMeetingsView / SupervisionMeetingMVS)
   - gpms-defense (DefenseManagementView / DefenseSessionMVS)
   - gpms-grading (GradingEvaluationView / TeamGradeRecordMVS)
   - gpms-reports (GPMSReportsView / GPMSReportsSummaryAPIView)
   - gpms-content-hub (GPMSContentHubView)
   - gpms-notifications (NotificationsInboxView / GPMSNotificationMVS)
   + PROCESS: gpms-team-invitations, gpms-defense-committees, gpms-grade-schemes,
     gpms-student-grades, gpms-reports-export
4. ضبط GroupScreenPermission و UserTypeScreens و RelatedScreenPermission (VIEW -> VIEW/SELECT فقط!)
   وضمان وصول GPMS University Admins (R04) الكامل إلى gpms-content-hub والكيانات المرتبطة به.
"""
from django.db import migrations


VIEW   = 1
ADD    = 2
EDIT   = 3
DELETE = 4
EXPORT = 6
SELECT = 10

READ_ONLY     = [VIEW, SELECT]
READ_ADD      = [VIEW, ADD, SELECT]
READ_ADD_EDIT = [VIEW, ADD, EDIT, EXPORT, SELECT]
FULL_CRUD     = [VIEW, ADD, EDIT, DELETE, EXPORT, SELECT]


NEW_VISIBLE_SCREENS = [
    {
        'route': 'gpms-supervision-meetings',
        'name_ar': 'اجتماعات الإشراف والمتابعة',
        'name_en': 'Supervision Meetings',
        'component': 'SupervisionMeetingsView',
        'path': 'gpms/supervision-meetings',
        'back_end_link': 'gpms/supervision-meeting/',
        'view': 'SupervisionMeetingMVS',
        'icon': 'mdi-calendar-account',
        'parent_route': 'gpms-teams-group',
        'order': 4,
        'is_report': False,
    },
    {
        'route': 'gpms-defense',
        'name_ar': 'لجان وجلسات المناقشة',
        'name_en': 'Defense Committees & Sessions',
        'component': 'DefenseManagementView',
        'path': 'gpms/defense',
        'back_end_link': 'gpms/defense-session/',
        'view': 'DefenseSessionMVS',
        'icon': 'mdi-account-tie-voice',
        'parent_route': 'gpms-guide-group',
        'order': 6,
        'is_report': False,
    },
    {
        'route': 'gpms-grading',
        'name_ar': 'التقييم والدرجات النهائية',
        'name_en': 'Grading & Evaluation',
        'component': 'GradingEvaluationView',
        'path': 'gpms/grading',
        'back_end_link': 'gpms/team-grade/',
        'view': 'TeamGradeRecordMVS',
        'icon': 'mdi-medal-outline',
        'parent_route': 'gpms-guide-group',
        'order': 7,
        'is_report': False,
    },
    {
        'route': 'gpms-reports',
        'name_ar': 'التقارير الرسمية والإحصائيات',
        'name_en': 'Official Reports',
        'component': 'GPMSReportsView',
        'path': 'gpms/reports',
        'back_end_link': 'gpms/reports/summary/',
        'view': 'GPMSReportsSummaryAPIView',
        'icon': 'mdi-chart-box-outline',
        'parent_route': 'gpms-projects-group',
        'order': 6,
        'is_report': True,
    },
    {
        'route': 'gpms-content-hub',
        'name_ar': 'مركز المحتوى والخدمات',
        'name_en': 'Content & Services Hub',
        'component': 'GPMSContentHubView',
        'path': 'gpms/content-hub',
        'back_end_link': 'gpms/announcement/',
        'view': None,
        'icon': 'mdi-bulletin-board',
        'parent_route': 'gpms-settings-group',
        'order': 5,
        'is_report': False,
    },
    {
        'route': 'gpms-notifications',
        'name_ar': 'مركز الإشعارات',
        'name_en': 'Notifications Inbox',
        'component': 'NotificationsInboxView',
        'path': 'gpms/notifications',
        'back_end_link': 'gpms/notification/',
        'view': 'GPMSNotificationMVS',
        'icon': 'mdi-bell-outline',
        'parent_route': None,
        'order': 2,
        'is_report': False,
    },
]

NEW_PROCESS_SCREENS = [
    {
        'route': 'gpms-team-invitations',
        'name_ar': 'دعوات الانضمام للفرق',
        'name_en': 'Team Invitations',
        'component': None,
        'path': 'gpms/team-invitations',
        'back_end_link': 'gpms/team-invitation/',
        'view': 'TeamInvitationMVS',
        'icon': 'mdi-email-fast-outline',
        'parent_route': 'gpms-teams-group',
        'order': 12,
    },
    {
        'route': 'gpms-defense-committees',
        'name_ar': 'لجان المناقشة',
        'name_en': 'Defense Committees',
        'component': None,
        'path': 'gpms/defense-committees',
        'back_end_link': 'gpms/defense-committee/',
        'view': 'DefenseCommitteeMVS',
        'icon': 'mdi-account-group-outline',
        'parent_route': 'gpms-guide-group',
        'order': 23,
    },
    {
        'route': 'gpms-grade-schemes',
        'name_ar': 'مخططات توزيع الدرجات',
        'name_en': 'Grade Schemes',
        'component': None,
        'path': 'gpms/grade-schemes',
        'back_end_link': 'gpms/grade-scheme/',
        'view': 'GradeSchemeMVS',
        'icon': 'mdi-scale-balance',
        'parent_route': 'gpms-guide-group',
        'order': 24,
    },
    {
        'route': 'gpms-student-grades',
        'name_ar': 'درجات الطلاب الفردية',
        'name_en': 'Student Individual Grades',
        'component': None,
        'path': 'gpms/student-grades',
        'back_end_link': 'gpms/student-grade/',
        'view': 'StudentIndividualGradeMVS',
        'icon': 'mdi-certificate-outline',
        'parent_route': 'gpms-guide-group',
        'order': 25,
    },
    {
        'route': 'gpms-reports-export',
        'name_ar': 'تصدير التقارير CSV',
        'name_en': 'Export Reports CSV',
        'component': None,
        'path': 'gpms/reports/export',
        'back_end_link': 'gpms/reports/export-csv/',
        'view': 'GPMSReportsExportCSVAPIView',
        'icon': 'mdi-file-delimited-outline',
        'parent_route': 'gpms-projects-group',
        'order': 12,
    },
]

# روابط القراءة فقط (VIEW -> VIEW/SELECT ONLY)
NEW_RELATED_LINKS = {
    'gpms-teams': ['gpms-team-invitations', 'gpms-withdrawal-requests'],
    'gpms-join-requests': ['gpms-withdrawal-requests', 'gpms-team-invitations'],
    'gpms-supervision-meetings': ['gpms-teams', 'gpms-team-members', 'gpms-ums-lookups'],
    'gpms-defense': ['gpms-defense-committees', 'gpms-teams', 'gpms-ums-lookups'],
    'gpms-grading': [
        'gpms-grade-schemes', 'gpms-student-grades', 'gpms-teams',
        'gpms-team-members', 'gpms-output-types', 'gpms-ums-lookups',
    ],
    'gpms-reports': ['gpms-reports-export', 'gpms-teams', 'gpms-ums-lookups'],
    'gpms-content-hub': [
        'gpms-contact-inquiries', 'gpms-announcements', 'gpms-content-pages',
        'gpms-roadmap-templates', 'gpms-master-roadmap-phases',
        'gpms-faq-categories', 'gpms-faqs', 'gpms-shared-services',
        'gpms-ecosystem-nodes', 'gpms-track-specializations',
        'gpms-project-tracks', 'gpms-output-types', 'gpms-ums-lookups',
    ],
}

USERTYPE_ADD_ROUTES = {
    1: ['gpms-notifications', 'gpms-supervision-meetings', 'gpms-defense'],
    2: ['gpms-notifications', 'gpms-supervision-meetings', 'gpms-defense', 'gpms-grading'],
    3: [
        'gpms-notifications', 'gpms-supervision-meetings', 'gpms-defense',
        'gpms-grading', 'gpms-reports', 'gpms-content-hub',
    ],
    4: ['gpms-notifications'],
    5: ['gpms-notifications', 'gpms-supervision-meetings', 'gpms-defense', 'gpms-grading', 'gpms-reports'],
}

GROUP_UPDATES = {
    'GPMS Administrators': {
        'visible': {
            'gpms-supervision-meetings': FULL_CRUD,
            'gpms-defense': FULL_CRUD,
            'gpms-grading': FULL_CRUD,
            'gpms-reports': FULL_CRUD,
            'gpms-content-hub': FULL_CRUD,
            'gpms-notifications': FULL_CRUD,
        },
        'related': {
            'gpms-withdrawal-requests': FULL_CRUD,
            'gpms-team-invitations': FULL_CRUD,
            'gpms-defense-committees': FULL_CRUD,
            'gpms-grade-schemes': FULL_CRUD,
            'gpms-student-grades': FULL_CRUD,
            'gpms-reports-export': FULL_CRUD,
        },
    },
    'GPMS University Admins': {
        'visible': {
            'gpms-supervision-meetings': READ_ADD_EDIT,
            'gpms-defense': READ_ADD_EDIT,
            'gpms-grading': READ_ADD_EDIT,
            'gpms-reports': READ_ONLY,
            'gpms-content-hub': READ_ADD_EDIT,
            'gpms-notifications': READ_ADD_EDIT,
        },
        'related': {
            'gpms-withdrawal-requests': READ_ADD_EDIT,
            'gpms-team-invitations': READ_ADD_EDIT,
            'gpms-defense-committees': READ_ADD_EDIT,
            'gpms-grade-schemes': READ_ADD_EDIT,
            'gpms-student-grades': READ_ADD_EDIT,
            'gpms-reports-export': READ_ONLY,
            # صلاحيات مركز المحتوى لمديري الجامعات (R04)
            'gpms-contact-inquiries': READ_ADD_EDIT,
            'gpms-announcements': READ_ADD_EDIT,
            'gpms-content-pages': READ_ADD_EDIT,
            'gpms-roadmap-templates': READ_ADD_EDIT,
            'gpms-master-roadmap-phases': READ_ADD_EDIT,
            'gpms-faq-categories': READ_ADD_EDIT,
            'gpms-shared-services': READ_ADD_EDIT,
            'gpms-ecosystem-nodes': READ_ADD_EDIT,
            'gpms-track-specializations': READ_ADD_EDIT,
        },
    },
    'GPMS Department Heads': {
        'visible': {
            'gpms-supervision-meetings': READ_ADD_EDIT,
            'gpms-defense': READ_ADD_EDIT,
            'gpms-grading': READ_ADD_EDIT,
            'gpms-reports': READ_ONLY,
            'gpms-notifications': READ_ADD_EDIT,
        },
        'related': {
            'gpms-withdrawal-requests': READ_ADD_EDIT,
            'gpms-team-invitations': READ_ONLY,
            'gpms-defense-committees': READ_ADD_EDIT,
            'gpms-grade-schemes': READ_ONLY,
            'gpms-student-grades': READ_ADD_EDIT,
            'gpms-reports-export': READ_ONLY,
        },
    },
    'GPMS Supervisors': {
        'visible': {
            'gpms-supervision-meetings': READ_ADD_EDIT,
            'gpms-defense': READ_ADD_EDIT,
            'gpms-grading': READ_ADD_EDIT,
            'gpms-reports': READ_ONLY,
            'gpms-notifications': READ_ADD_EDIT,
        },
        'related': {
            'gpms-team-invitations': READ_ONLY,
            'gpms-defense-committees': READ_ONLY,
            'gpms-grade-schemes': READ_ONLY,
            'gpms-student-grades': READ_ADD_EDIT,
            'gpms-reports-export': READ_ONLY,
        },
    },
    'GPMS Data Entry': {
        'visible': {
            'gpms-reports': READ_ONLY,
            'gpms-settings-group': READ_ONLY,
            'gpms-content-hub': READ_ADD_EDIT,
            'gpms-notifications': READ_ADD_EDIT,
        },
        'related': {
            'gpms-reports-export': READ_ONLY,
        },
    },
    'GPMS Students': {
        'visible': {
            'gpms-supervision-meetings': READ_ONLY,
            'gpms-defense': READ_ONLY,
            'gpms-grading': READ_ONLY,
            'gpms-notifications': READ_ADD_EDIT,
        },
        'related': {
            'gpms-withdrawal-requests': READ_ADD,
            'gpms-team-invitations': READ_ADD_EDIT,
            'gpms-defense-committees': READ_ONLY,
            'gpms-grade-schemes': READ_ONLY,
            'gpms-student-grades': READ_ONLY,
        },
    },
    'GPMS Read Only': {
        'visible': {
            'gpms-supervision-meetings': READ_ONLY,
            'gpms-defense': READ_ONLY,
            'gpms-notifications': READ_ADD_EDIT,
        },
        'related': {
            'gpms-defense-committees': READ_ONLY,
            'gpms-grade-schemes': READ_ONLY,
        },
    },
}


def seed_p2_screens_and_clean_ghosts(apps, schema_editor):
    System = apps.get_model('screens', 'System')
    CompanySystem = apps.get_model('screens', 'CompanySystem')
    Screen = apps.get_model('screens', 'Screen')
    ScreenPermission = apps.get_model('screens', 'ScreenPermission')
    GroupScreenPermission = apps.get_model('screens', 'GroupScreenPermission')
    RelatedScreenPermission = apps.get_model('screens', 'RelatedScreenPermission')
    UserTypeScreens = apps.get_model('screens', 'UserTypeScreens')
    CustomGroup = apps.get_model('usermanager', 'CustomGroup')

    sys1 = (
        System.objects.filter(name_en__in=['GPMS System', 'GPMS']).order_by('id').first()
        or System.objects.filter(id=1).first()
        or System.objects.order_by('id').first()
    )
    if not sys1:
        return

    # ── 1. تنظيف الأنظمة الشبحية المكررة لـ GPMS فقط (بدون لمس أي نظام UMS) ──
    ghost_systems = list(System.objects.filter(name_en='GPMS').exclude(id=sys1.id))
    for gsys in ghost_systems:
        ghost_screen_ids = list(
            Screen.objects.filter(fk_default_system_id=gsys.id).values_list('id', flat=True)
        )
        if ghost_screen_ids:
            ghost_sp_ids = list(
                ScreenPermission.objects.filter(fk_screen_id__in=ghost_screen_ids).values_list('id', flat=True)
            )
            if ghost_sp_ids:
                GroupScreenPermission.objects.filter(fk_screen_permission_id__in=ghost_sp_ids).delete()
                RelatedScreenPermission.objects.filter(fk_screen_permission_id__in=ghost_sp_ids).delete()
                RelatedScreenPermission.objects.filter(fk_related_permission_id__in=ghost_sp_ids).delete()
                ScreenPermission.objects.filter(id__in=ghost_sp_ids).delete()
            UserTypeScreens.objects.filter(fk_screen_id__in=ghost_screen_ids).delete()
            Screen.objects.filter(id__in=ghost_screen_ids).delete()
        CompanySystem.objects.filter(fk_system_id=gsys.id).delete()
        gsys.delete()

    # تحميل خريطة الشاشات الحالية
    screens_by_route = {
        sc.route: sc
        for sc in Screen.objects.filter(is_deleted=False)
        if sc.route
    }

    # ── 2. توحيد شاشة الانضمام والانسحاب في القائمة الجانبية ──
    join_sc = screens_by_route.get('gpms-join-requests')
    if join_sc:
        join_sc.name_ar = 'طلبات الانضمام والانسحاب'
        join_sc.name_en = 'Join & Withdrawal Requests'
        join_sc.save()

    withdraw_sc = screens_by_route.get('gpms-withdrawal-requests')
    if withdraw_sc:
        withdraw_sc.screen_type = 2  # PROCESS — تبقى الصلاحيات والـ route دون تكرار في القائمة
        withdraw_sc.save()
        UserTypeScreens.objects.filter(fk_screen=withdraw_sc).delete()

    # ── 3. إنشاء/تحديث الشاشات المرئية الست الجديدة (screen_type=1) ──
    base_screen_defaults = {
        'is_active': True,
        'is_deleted': False,
        'type_of_screen': 3,
        'type_of_main_system': 'access-login-role-university-management-system',
        'company_level': 50,
        'for_admin': True,
        'for_ministry': True,
        'for_governorate': True,
        'for_directorate': True,
        'for_region': True,
        'for_company': True,
        'for_college': True,
        'fk_default_system': sys1,
    }

    for spec in NEW_VISIBLE_SCREENS:
        parent_sc = screens_by_route.get(spec['parent_route']) if spec['parent_route'] else None
        defaults = {
            **base_screen_defaults,
            'name_ar': spec['name_ar'],
            'name_en': spec['name_en'],
            'component': spec['component'],
            'path': spec['path'],
            'back_end_link': spec['back_end_link'],
            'view': spec['view'],
            'icon': spec['icon'],
            'fk_parent_screen': parent_sc,
            'screen_type': 1,
            'is_report': spec['is_report'],
            'order_in_default_system': spec['order'],
        }
        sc = Screen.objects.filter(route=spec['route']).first()
        if sc:
            for k, v in defaults.items():
                setattr(sc, k, v)
            sc.save()
        else:
            sc = Screen.objects.create(route=spec['route'], **defaults)
        screens_by_route[spec['route']] = sc

    # ── 4. إنشاء/تحديث شاشات العمليات المساندة (screen_type=2 PROCESS) ──
    for spec in NEW_PROCESS_SCREENS:
        parent_sc = screens_by_route.get(spec['parent_route']) if spec['parent_route'] else None
        defaults = {
            **base_screen_defaults,
            'name_ar': spec['name_ar'],
            'name_en': spec['name_en'],
            'component': spec['component'],
            'path': spec['path'],
            'back_end_link': spec['back_end_link'],
            'view': spec['view'],
            'icon': spec['icon'],
            'fk_parent_screen': parent_sc,
            'screen_type': 2,
            'is_report': False,
            'order_in_default_system': spec['order'],
        }
        sc = Screen.objects.filter(route=spec['route']).first()
        if sc:
            for k, v in defaults.items():
                setattr(sc, k, v)
            sc.save()
        else:
            sc = Screen.objects.create(route=spec['route'], **defaults)
        screens_by_route[spec['route']] = sc

    # ── 5. ضمان وجود ScreenPermission لجميع الشاشات (1, 2, 3, 4, 6, 10) ──
    sp_map = {}
    for route, sc in screens_by_route.items():
        for op in FULL_CRUD:
            sp, _ = ScreenPermission.objects.get_or_create(
                fk_screen=sc,
                operation_type=op,
            )
            sp_map[(route, op)] = sp

    # ── 6. إضافة روابط RelatedScreenPermission للقراءة فقط (VIEW -> VIEW/SELECT ONLY) ──
    for parent_route, child_routes in NEW_RELATED_LINKS.items():
        parent_view_sp = sp_map.get((parent_route, VIEW))
        if not parent_view_sp:
            continue
        for child_route in child_routes:
            for child_op in (VIEW, SELECT):
                child_sp = sp_map.get((child_route, child_op))
                if child_sp:
                    RelatedScreenPermission.objects.get_or_create(
                        fk_screen_permission=parent_view_sp,
                        fk_related_permission=child_sp,
                    )

    # ── 7. تحديث UserTypeScreens للشاشات المرئية الجديدة فقط ──
    for ut_id, routes in USERTYPE_ADD_ROUTES.items():
        for route in routes:
            sc = screens_by_route.get(route)
            if sc and sc.screen_type == 1:
                UserTypeScreens.objects.get_or_create(user_type_id=ut_id, fk_screen=sc)

    # ── 8. تحديث GroupScreenPermission لكل مجموعة رسمية ──
    for group_name_en, cfg in GROUP_UPDATES.items():
        grp = CustomGroup.objects.filter(name_en=group_name_en).first()
        if not grp:
            continue

        # تحديث صلاحيات الشاشات المرئية الجديدة
        for route, ops in cfg.get('visible', {}).items():
            for op in ops:
                sp = sp_map.get((route, op))
                if sp:
                    GroupScreenPermission.objects.update_or_create(
                        group_id=grp.id,
                        fk_screen_permission=sp,
                        defaults={'is_related': False},
                    )

        # تحديث صلاحيات الشاشات المساندة (PROCESS)
        for route, ops in cfg.get('related', {}).items():
            for op in ops:
                sp = sp_map.get((route, op))
                if sp:
                    GroupScreenPermission.objects.update_or_create(
                        group_id=grp.id,
                        fk_screen_permission=sp,
                        defaults={'is_related': True},
                    )


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('gpms', '0015_p2_defense_grading_supervision_notifications_invitations'),
    ]

    operations = [
        migrations.RunPython(seed_p2_screens_and_clean_ghosts, noop_reverse),
    ]

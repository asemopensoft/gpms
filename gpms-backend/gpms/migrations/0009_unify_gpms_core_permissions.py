"""
gpms/migrations/0009_unify_gpms_core_permissions.py

توحيد هيكلية صلاحيات GPMS لتطابق 100% هيكلية نظام الجامعات (UMS) والبوابة وOpenSoftCoreV41:
1. دمج شاشات GPMS في نظام واحد فقط (System id=1) بحيث يحمل كل سجل Screen معاً:
   route + path + component (للواجهة وv-auth والقائمة) و view (لـ CorePermission في الباكند).
2. نقل الشاشات الخلفية المساندة (12 ViewSet/APIView) إلى System 1 بنوع screen_type=2 (PROCESS)
   بحيث تعمل مع CorePermission وRelatedScreenPermission دون إظهار عناصر غير قابلة للنقر في القائمة الجانبية.
3. حذف/تنظيف System 3 المكرر وشاشاته المكررة لمنع انقسام التبويبات في شاشة المجموعات.
4. إصلاح ثغرة منح operation_type=4 (DETAIL_SCREEN = DELETE) للمجموعات غير المخوّلة بالحذف.
5. ضبط UserTypeScreens وRelatedScreenPermission وis_related=True بحيث لا يرى الطالب شاشات الإدارة
   والتصنيفات بينما تستمر القوائم المنسدلة بالعمل (200 OK).
6. ضبط fk_user_type للمجموعات وإزالة ارتباط المستخدمين بالمجموعة القديمة GPMS Users Group (id=1).
"""
from django.db import migrations


VIEW   = 1
ADD    = 2
EDIT   = 3
DELETE = 4   # DETAIL_SCREEN = destroy / HTTP DELETE في OpenSoftCoreV41
EXPORT = 6
SELECT = 10

READ_ONLY     = [VIEW, SELECT]
READ_ADD      = [VIEW, ADD, SELECT]
READ_ADD_EDIT = [VIEW, ADD, EDIT, EXPORT, SELECT]
FULL_CRUD     = [VIEW, ADD, EDIT, DELETE, EXPORT, SELECT]

# ربط route في System 1 باسم ViewSet/APIView في الباكند
ROUTE_TO_VIEW = {
    'gpms-dashboard':           'GPMSDashboardAPIView',
    'gpms-suggested-projects':  'SuggestedProjectMVS',
    'gpms-executed-projects':   'ExecutedProjectMVS',
    'gpms-teams':               'ProjectTeamMVS',
    'gpms-team-members':        'TeamMemberMVS',
    'gpms-join-requests':       'TeamJoinRequestMVS',
    'gpms-withdrawal-requests': 'TeamWithdrawalRequestMVS',
    'gpms-team-decisions':      'TeamDecisionLogMVS',
    'gpms-student-suggestions': 'StudentSuggestionMVS',
    'gpms-proposals':           'StudentProposalMVS',
    'gpms-proposal-versions':   'ProposalVersionMVS',
    'gpms-journey-steps':       'JourneyStepMVS',
    'gpms-criteria-sets':       'CriteriaSetMVS',
    'gpms-selection-criteria':  'SelectionCriterionMVS',
    'gpms-roadmap-templates':   'RoadmapTemplateMVS',
    'gpms-yearly-roadmaps':     'YearlyRoadmapMVS',
    'gpms-shared-services':     'SharedServiceMVS',
    'gpms-output-types':        'OutputTypeMVS',
    'gpms-project-tracks':      'ProjectTrackMVS',
    'gpms-difficulty-levels':   'DifficultyLevelMVS',
    'gpms-target-sectors':      'TargetSectorMVS',
    'gpms-tags':                'TagMVS',
    'gpms-faqs':                'FAQMVS',
    'gpms-system-settings':     'SystemSettingMVS',
    'gpms-audit-logs':          'AuditLogMVS',
}

# الشاشات المساندة (لا تظهر في Sidebar لأنها screen_type=2 PROCESS) وتُنقل إلى System 1
SUPPORTING_VIEWS = [
    ('UMSLookupsAPIView',             'بيانات UMS المرجعية',     'UMS Lookups',             'gpms-ums-lookups',            READ_ONLY),
    ('ProposalReviewMVS',             'مراجعات المقترحات',       'Proposal Reviews',        'gpms-proposal-reviews',       FULL_CRUD),
    ('MasterRoadmapPhaseMVS',         'مراحل الخارطة الرئيسية',  'Master Roadmap Phases',   'gpms-master-roadmap-phases',  FULL_CRUD),
    ('YearlyRoadmapPhaseMVS',         'مراحل الخارطة السنوية',   'Yearly Roadmap Phases',   'gpms-yearly-roadmap-phases',  FULL_CRUD),
    ('TeamProgressUpdateMVS',         'تحديثات تقدم الفريق',     'Team Progress Updates',   'gpms-team-progress-updates',  FULL_CRUD),
    ('ProjectTrackSpecializationMVS', 'تخصصات المسارات',         'Track Specializations',   'gpms-track-specializations',  FULL_CRUD),
    ('FAQCategoryMVS',                'تصنيفات الأسئلة الشائعة', 'FAQ Categories',          'gpms-faq-categories',         FULL_CRUD),
    ('ContentPageMVS',                'صفحات المحتوى',           'Content Pages',           'gpms-content-pages',          FULL_CRUD),
    ('AnnouncementMVS',               'الإعلانات',               'Announcements',           'gpms-announcements',          FULL_CRUD),
    ('ContactInquiryMVS',             'الاستفسارات',             'Contact Inquiries',       'gpms-contact-inquiries',      FULL_CRUD),
    ('EcosystemNodeMVS',              'العقد المؤسسي',           'Ecosystem Nodes',         'gpms-ecosystem-nodes',        FULL_CRUD),
    ('UserRoleAssignmentMVS',         'تعيينات الأدوار',         'User Role Assignments',   'gpms-user-role-assignments',  FULL_CRUD),
]

# الشاشات المرتبطة الرسمية في Core (RelatedScreenPermission): parent_route -> [related_routes]
RELATED_SCREEN_LINKS = {
    'gpms-suggested-projects': [
        'gpms-output-types', 'gpms-project-tracks', 'gpms-difficulty-levels',
        'gpms-target-sectors', 'gpms-tags', 'gpms-ums-lookups',
    ],
    'gpms-student-portal': [
        'gpms-suggested-projects', 'gpms-project-tracks', 'gpms-ecosystem-nodes',
        'gpms-shared-services', 'gpms-contact-inquiries', 'gpms-ums-lookups',
    ],
    'gpms-teams': [
        'gpms-team-members', 'gpms-join-requests', 'gpms-withdrawal-requests',
        'gpms-team-decisions', 'gpms-ums-lookups',
    ],
    'gpms-proposals': [
        'gpms-proposal-versions', 'gpms-proposal-reviews', 'gpms-criteria-sets',
        'gpms-selection-criteria', 'gpms-teams', 'gpms-ums-lookups',
    ],
    'gpms-student-suggestions': [
        'gpms-output-types', 'gpms-project-tracks', 'gpms-ums-lookups',
    ],
    'gpms-yearly-roadmaps': [
        'gpms-yearly-roadmap-phases', 'gpms-team-progress-updates',
        'gpms-teams', 'gpms-ums-lookups',
    ],
    'gpms-criteria-sets': [
        'gpms-selection-criteria', 'gpms-project-tracks', 'gpms-ums-lookups',
    ],
    'gpms-faqs': [
        'gpms-faq-categories',
    ],
}

# شاشات الإدارة البحتة التي لا تدخل في UserTypeScreens للطالب (2) أو المشرف (5)
ADMIN_ONLY_ROUTES = {
    'gpms-users', 'gpms-user-types', 'gpms-groups',
    'users', 'user-type', 'groups',
    'gpms-user-role-assignments',
    'gpms-system-settings', 'gpms-audit-logs',
}

STUDENT_EXCLUDED_SIDEBAR_FOLDERS = {
    'gpms-classifications-group',
}

# تعريف المجموعات: name_en -> (fk_user_type_id, visible_permissions, related_permissions)
# visible_permissions: {route: [ops]} -> is_related=False (تظهر في القائمة الجانبية)
# related_permissions: {route: [ops]} -> is_related=True  (تسمح باستدعاء API دون إظهارها في القائمة)
ALL_GPMS_SIDEBAR_ROUTES = [
    'gpms-dashboard', 'gpms-student-portal',
    'gpms-projects-group', 'gpms-suggested-projects', 'gpms-executed-projects',
    'gpms-teams-group', 'gpms-teams', 'gpms-team-members', 'gpms-join-requests',
    'gpms-withdrawal-requests', 'gpms-team-decisions',
    'gpms-proposals-group', 'gpms-student-suggestions', 'gpms-proposals', 'gpms-proposal-versions',
    'gpms-guide-group', 'gpms-journey-steps', 'gpms-criteria-sets', 'gpms-selection-criteria',
    'gpms-roadmap-templates', 'gpms-yearly-roadmaps', 'gpms-shared-services',
    'gpms-classifications-group', 'gpms-output-types', 'gpms-project-tracks',
    'gpms-difficulty-levels', 'gpms-target-sectors', 'gpms-tags',
    'gpms-settings-group', 'gpms-faqs', 'gpms-system-settings', 'gpms-audit-logs',
    'gpms-users', 'gpms-user-types', 'gpms-groups',
]

ALL_SUPPORTING_ROUTES = [item[3] for item in SUPPORTING_VIEWS]
USER_MGMT_SYSTEM2_ROUTES = ['users', 'user-type', 'groups']


def unify_gpms_core_permissions(apps, schema_editor):
    System = apps.get_model('screens', 'System')
    Screen = apps.get_model('screens', 'Screen')
    ScreenPermission = apps.get_model('screens', 'ScreenPermission')
    GroupScreenPermission = apps.get_model('screens', 'GroupScreenPermission')
    RelatedScreenPermission = apps.get_model('screens', 'RelatedScreenPermission')
    UserTypeScreens = apps.get_model('screens', 'UserTypeScreens')
    CustomGroup = apps.get_model('usermanager', 'CustomGroup')
    User = apps.get_model('usermanager', 'User')
    UserType = apps.get_model('usermanager', 'UserType')

    # ضمان وجود أنواع المستخدمين القياسية (1..5) على قواعد الاختبار الفارغة
    for ut_id, ut_ar, ut_en in (
        (1, 'عام', 'public'),
        (2, 'طالب', 'student'),
        (3, 'موظف', 'employee'),
        (4, 'ولي أمر', 'guardian'),
        (5, 'مدرس', 'teacher'),
    ):
        UserType.objects.get_or_create(
            id=ut_id,
            defaults={'name_ar': ut_ar, 'name_en': ut_en, 'is_active': True},
        )

    sys1 = (
        System.objects.filter(name_en__in=['GPMS System', 'GPMS']).order_by('id').first()
        or System.objects.filter(id=1).first()
        or System.objects.first()
    )
    if not sys1:
        return

    # ── 1. تفريغ view من شاشات GPMS المكررة فقط (دون لمس أي نظام UMS آخر!) ──
    sys3 = System.objects.filter(id=3, name_en__in=['GPMS', 'GPMS System']).exclude(id=sys1.id).first()
    supporting_view_names = {item[0] for item in SUPPORTING_VIEWS}
    supporting_route_by_view = {item[0]: item[3] for item in SUPPORTING_VIEWS}
    view_to_route = {v: r for r, v in ROUTE_TO_VIEW.items()}

    if sys3:
        # الشاشات المساندة في System 3 تُنقل إلى System 1 بنوع screen_type=2 (PROCESS)
        for view_name, name_ar, name_en, route, _ops in SUPPORTING_VIEWS:
            sc = Screen.objects.filter(view=view_name, fk_default_system_id=sys3.id).first()
            if sc:
                sc.fk_default_system_id = sys1.id
                sc.fk_parent_screen = None
                sc.screen_type = 2  # PROCESS (مخفي من القائمة الجانبية)
                sc.route = route
                sc.path = None
                sc.is_active = True
                sc.is_deleted = False
                sc.for_company = True
                sc.for_college = True
                sc.save()

        # حذف الشاشات المكررة المتبقية في System 3 وحذف System 3 نفسه
        dup_screens = Screen.objects.filter(fk_default_system_id=sys3.id)
        dup_sp_ids = list(ScreenPermission.objects.filter(fk_screen__in=dup_screens).values_list('id', flat=True))
        if dup_sp_ids:
            GroupScreenPermission.objects.filter(fk_screen_permission_id__in=dup_sp_ids).delete()
            RelatedScreenPermission.objects.filter(fk_screen_permission_id__in=dup_sp_ids).delete()
            RelatedScreenPermission.objects.filter(fk_related_permission_id__in=dup_sp_ids).delete()
            ScreenPermission.objects.filter(id__in=dup_sp_ids).delete()
        UserTypeScreens.objects.filter(fk_screen__in=dup_screens).delete()
        dup_screens.delete()
        sys3.delete()

    # التأكد من وجود جميع الشاشات المساندة في System 1 وضبط route و screen_type لها
    for view_name, name_ar, name_en, route, _ops in SUPPORTING_VIEWS:
        sc = Screen.objects.filter(view=view_name).first()
        if sc:
            changed = []
            if sc.fk_default_system_id != sys1.id:
                sc.fk_default_system_id = sys1.id
                changed.append('fk_default_system_id')
            if sc.route != route:
                sc.route = route
                changed.append('route')
            if sc.screen_type != 2:
                sc.screen_type = 2
                changed.append('screen_type')
            if not sc.for_company or not sc.for_college or not sc.is_active:
                sc.for_company = True
                sc.for_college = True
                sc.is_active = True
                changed.extend(['for_company', 'for_college', 'is_active'])
            if changed:
                sc.save()
        else:
            Screen.objects.create(
                name_ar=name_ar,
                name_en=name_en,
                route=route,
                path=None,
                view=view_name,
                fk_default_system_id=sys1.id,
                fk_parent_screen=None,
                screen_type=2,
                order_in_default_system=99,
                company_level=50,
                type_of_main_system='university',
                for_admin=True,
                for_ministry=False,
                for_governorate=False,
                for_directorate=False,
                for_region=False,
                for_company=True,
                for_college=True,
                is_active=True,
                is_deleted=False,
                is_report=False,
                has_sync_push=False,
                has_sync_pull=False,
            )

    # ── 2. ربط كل شاشة في System 1 بـ view و route الصحيحين وضمان وجود مجلدات القائمة وScreenPermissions ──
    FOLDER_DEFS = [
        ('gpms-projects-group',        'Projects Management',  'إدارة المشاريع',         3, 1),
        ('gpms-teams-group',           'Teams Management',     'إدارة الفرق',            3, 2),
        ('gpms-proposals-group',       'Proposals Management', 'إدارة المقترحات',        3, 3),
        ('gpms-guide-group',           'Evaluation',           'الإرشاد والتقييم الأكاديمي', 3, 4),
        ('gpms-classifications-group', 'Classifications',      'التصنيفات والمرجعيات',   3, 5),
        ('gpms-settings-group',        'Content & Settings',   'إعدادات المنظومة والتدقيق', 3, 6),
        ('gpms-student-portal',        'Student Portal',       'بوابة الطالب',           1, 0),
    ]
    for f_route, f_en, f_ar, f_type, f_order in FOLDER_DEFS:
        sc = (
            Screen.objects.filter(route=f_route, is_deleted=False).first()
            or Screen.objects.filter(name_en=f_en, fk_default_system_id=sys1.id, is_deleted=False).first()
        )
        if sc:
            changed = []
            if sc.route != f_route:
                sc.route = f_route
                changed.append('route')
            if not sc.for_company or not sc.for_college or not sc.is_active:
                sc.for_company = True
                sc.for_college = True
                sc.is_active = True
                changed.extend(['for_company', 'for_college', 'is_active'])
            if changed:
                sc.save()
        else:
            Screen.objects.create(
                name_ar=f_ar,
                name_en=f_en,
                route=f_route,
                fk_default_system_id=sys1.id,
                fk_parent_screen=None,
                screen_type=f_type,
                order_in_default_system=f_order,
                company_level=50,
                type_of_main_system='university',
                for_admin=True,
                for_company=True,
                for_college=True,
                is_active=True,
                is_deleted=False,
                is_report=False,
                has_sync_push=False,
                has_sync_pull=False,
            )

    screen_by_route = {}
    for sc in Screen.objects.filter(fk_default_system_id__in=[sys1.id, 1, 2], is_deleted=False):
        if sc.route in ROUTE_TO_VIEW and sc.view != ROUTE_TO_VIEW[sc.route]:
            sc.view = ROUTE_TO_VIEW[sc.route]
            sc.for_company = True
            sc.for_college = True
            sc.is_active = True
            sc.save()
        elif not sc.route and sc.view in view_to_route:
            sc.route = view_to_route[sc.view]
            sc.for_company = True
            sc.for_college = True
            sc.is_active = True
            sc.save()
        elif not sc.route and sc.view in supporting_route_by_view:
            sc.route = supporting_route_by_view[sc.view]
            sc.screen_type = 2
            sc.for_company = True
            sc.for_college = True
            sc.is_active = True
            sc.save()
        if sc.route:
            screen_by_route[sc.route] = sc

    # ضمان وجود ScreenPermission للعمليات [1, 2, 3, 4, 6, 10] على كل شاشة
    sp_map = {}  # (route, op) -> ScreenPermission
    for route, sc in screen_by_route.items():
        for op in FULL_CRUD:
            sp, _ = ScreenPermission.objects.get_or_create(
                fk_screen=sc,
                operation_type=op,
            )
            sp_map[(route, op)] = sp

    # ── 3. ضبط UserTypeScreens بشكل دقيق حسب نوع المستخدم (1=public, 2=student, 3=employee, 4=guardian, 5=teacher) ──
    for route, sc in screen_by_route.items():
        if sc.fk_default_system_id == 2 or route in ADMIN_ONLY_ROUTES:
            allowed_uts = [1, 3]
        elif route in STUDENT_EXCLUDED_SIDEBAR_FOLDERS:
            allowed_uts = [1, 3, 5]
        else:
            allowed_uts = [1, 2, 3, 5]

        UserTypeScreens.objects.filter(fk_screen=sc).exclude(user_type_id__in=allowed_uts).delete()
        for ut_id in allowed_uts:
            UserTypeScreens.objects.get_or_create(user_type_id=ut_id, fk_screen=sc)

    # ── 4. تسجيل RelatedScreenPermission الرسمية بين الشاشات الرئيسية والشاشات المرجعية ──
    for parent_route, child_routes in RELATED_SCREEN_LINKS.items():
        parent_sp = sp_map.get((parent_route, VIEW))
        if not parent_sp:
            continue
        for child_route in child_routes:
            for op in (VIEW, SELECT):
                child_sp = sp_map.get((child_route, op))
                if child_sp:
                    RelatedScreenPermission.objects.get_or_create(
                        fk_screen_permission=parent_sp,
                        fk_related_permission=child_sp,
                    )

    # ── 5. تعريف صلاحيات كل مجموعة بدقة (بدون منح DELETE=4 لغير المديرين!) ──
    groups_matrix = {
        # مديرو GPMS: صلاحيات كاملة على كل الشاشات وإدارة المستخدمين
        'GPMS Administrators': {
            'fk_user_type_id': 1,
            'visible': {
                **{r: FULL_CRUD for r in ALL_GPMS_SIDEBAR_ROUTES},
                **{r: FULL_CRUD for r in USER_MGMT_SYSTEM2_ROUTES},
            },
            'related': {r: FULL_CRUD for r in ALL_SUPPORTING_ROUTES},
        },
        # مدخلو البيانات: مشاريع وتصنيفات وإرشاد ومحتوى (بدون حذف، بدون إدارة مستخدمين)
        'GPMS Data Entry': {
            'fk_user_type_id': 3,
            'visible': {
                'gpms-dashboard':             READ_ONLY,
                'gpms-projects-group':        READ_ONLY,
                'gpms-suggested-projects':    READ_ADD_EDIT,
                'gpms-executed-projects':     READ_ONLY,
                'gpms-teams-group':           READ_ONLY,
                'gpms-teams':                 READ_ONLY,
                'gpms-proposals-group':       READ_ONLY,
                'gpms-student-suggestions':   READ_ONLY,
                'gpms-proposals':             READ_ONLY,
                'gpms-guide-group':           READ_ONLY,
                'gpms-journey-steps':         READ_ADD_EDIT,
                'gpms-criteria-sets':         READ_ADD_EDIT,
                'gpms-selection-criteria':    READ_ADD_EDIT,
                'gpms-roadmap-templates':     READ_ADD_EDIT,
                'gpms-yearly-roadmaps':       READ_ADD_EDIT,
                'gpms-shared-services':       READ_ADD_EDIT,
                'gpms-classifications-group': READ_ONLY,
                'gpms-output-types':          READ_ADD_EDIT,
                'gpms-project-tracks':        READ_ADD_EDIT,
                'gpms-difficulty-levels':     READ_ADD_EDIT,
                'gpms-target-sectors':        READ_ADD_EDIT,
                'gpms-tags':                  READ_ADD_EDIT,
                'gpms-settings-group':        READ_ONLY,
                'gpms-faqs':                  READ_ADD_EDIT,
            },
            'related': {
                'gpms-ums-lookups':             READ_ONLY,
                'gpms-master-roadmap-phases':   READ_ADD_EDIT,
                'gpms-yearly-roadmap-phases':   READ_ADD_EDIT,
                'gpms-track-specializations':   READ_ADD_EDIT,
                'gpms-faq-categories':          READ_ADD_EDIT,
                'gpms-content-pages':           READ_ADD_EDIT,
                'gpms-announcements':           READ_ADD_EDIT,
                'gpms-ecosystem-nodes':         READ_ADD_EDIT,
                'gpms-team-progress-updates':   READ_ONLY,
                'gpms-team-members':            READ_ONLY,
                'gpms-proposal-versions':       READ_ONLY,
                'gpms-proposal-reviews':        READ_ONLY,
            },
        },
        # مديرو الجامعات: المشاريع والفرق وطلباتها والخطط السنوية
        'GPMS University Admins': {
            'fk_user_type_id': 3,
            'visible': {
                'gpms-dashboard':           READ_ONLY,
                'gpms-projects-group':      READ_ONLY,
                'gpms-suggested-projects':  READ_ADD_EDIT,
                'gpms-executed-projects':   READ_ONLY,
                'gpms-teams-group':         READ_ONLY,
                'gpms-teams':               READ_ADD_EDIT,
                'gpms-team-members':        READ_ADD_EDIT,
                'gpms-join-requests':       READ_ADD_EDIT,
                'gpms-withdrawal-requests': READ_ADD_EDIT,
                'gpms-team-decisions':      READ_ONLY,
                'gpms-proposals-group':     READ_ONLY,
                'gpms-student-suggestions': READ_ADD_EDIT,
                'gpms-proposals':           READ_ONLY,
                'gpms-proposal-versions':   READ_ONLY,
                'gpms-guide-group':         READ_ONLY,
                'gpms-journey-steps':       READ_ONLY,
                'gpms-criteria-sets':       READ_ADD_EDIT,
                'gpms-selection-criteria':  READ_ADD_EDIT,
                'gpms-yearly-roadmaps':     READ_ADD_EDIT,
                'gpms-settings-group':      READ_ONLY,
                'gpms-faqs':                READ_ONLY,
                'gpms-audit-logs':          READ_ONLY,
            },
            'related': {
                'gpms-ums-lookups':           READ_ONLY,
                'gpms-output-types':          READ_ONLY,
                'gpms-project-tracks':        READ_ONLY,
                'gpms-difficulty-levels':     READ_ONLY,
                'gpms-target-sectors':        READ_ONLY,
                'gpms-tags':                  READ_ONLY,
                'gpms-yearly-roadmap-phases': READ_ADD_EDIT,
                'gpms-team-progress-updates': READ_ADD_EDIT,
                'gpms-proposal-reviews':      READ_ONLY,
                'gpms-shared-services':       READ_ONLY,
                'gpms-ecosystem-nodes':       READ_ONLY,
                'gpms-contact-inquiries':     READ_ADD_EDIT,
                'gpms-faq-categories':        READ_ONLY,
                'gpms-announcements':         READ_ONLY,
            },
        },
        # رؤساء الأقسام: اعتماد الفرق والمقترحات (chair-decision POST / approve PATCH) والطلبات
        'GPMS Department Heads': {
            'fk_user_type_id': 3,
            'visible': {
                'gpms-dashboard':           READ_ONLY,
                'gpms-projects-group':      READ_ONLY,
                'gpms-suggested-projects':  READ_ONLY,
                'gpms-executed-projects':   READ_ONLY,
                'gpms-teams-group':         READ_ONLY,
                'gpms-teams':               READ_ADD_EDIT,
                'gpms-team-members':        READ_ONLY,
                'gpms-join-requests':       READ_ADD_EDIT,
                'gpms-withdrawal-requests': READ_ADD_EDIT,
                'gpms-team-decisions':      READ_ONLY,
                'gpms-proposals-group':     READ_ONLY,
                'gpms-student-suggestions': READ_ADD_EDIT,
                'gpms-proposals':           READ_ADD_EDIT,
                'gpms-proposal-versions':   READ_ONLY,
                'gpms-guide-group':         READ_ONLY,
                'gpms-journey-steps':       READ_ONLY,
                'gpms-criteria-sets':       READ_ADD_EDIT,
                'gpms-selection-criteria':  READ_ADD_EDIT,
                'gpms-yearly-roadmaps':     READ_ONLY,
                'gpms-settings-group':      READ_ONLY,
                'gpms-faqs':                READ_ONLY,
            },
            'related': {
                'gpms-ums-lookups':           READ_ONLY,
                'gpms-output-types':          READ_ONLY,
                'gpms-project-tracks':        READ_ONLY,
                'gpms-difficulty-levels':     READ_ONLY,
                'gpms-target-sectors':        READ_ONLY,
                'gpms-tags':                  READ_ONLY,
                'gpms-proposal-reviews':      READ_ADD_EDIT,
                'gpms-yearly-roadmap-phases': READ_ONLY,
                'gpms-team-progress-updates': READ_ADD_EDIT,
                'gpms-shared-services':       READ_ONLY,
                'gpms-ecosystem-nodes':       READ_ONLY,
                'gpms-faq-categories':        READ_ONLY,
                'gpms-announcements':         READ_ONLY,
            },
        },
        # المشرفون الأكاديميون: مراجعة البروبوزل وتقدم الفرق فقط
        'GPMS Supervisors': {
            'fk_user_type_id': 5,
            'visible': {
                'gpms-dashboard':          READ_ONLY,
                'gpms-projects-group':     READ_ONLY,
                'gpms-suggested-projects': READ_ONLY,
                'gpms-executed-projects':  READ_ONLY,
                'gpms-teams-group':        READ_ONLY,
                'gpms-teams':              READ_ONLY,
                'gpms-proposals-group':    READ_ONLY,
                'gpms-proposals':          READ_ADD_EDIT,  # supervisor-review = POST
                'gpms-proposal-versions':  READ_ONLY,
                'gpms-guide-group':        READ_ONLY,
                'gpms-journey-steps':      READ_ONLY,
                'gpms-yearly-roadmaps':    READ_ONLY,
                'gpms-settings-group':     READ_ONLY,
                'gpms-faqs':               READ_ONLY,
            },
            'related': {
                'gpms-ums-lookups':           READ_ONLY,
                'gpms-output-types':          READ_ONLY,
                'gpms-project-tracks':        READ_ONLY,
                'gpms-difficulty-levels':     READ_ONLY,
                'gpms-target-sectors':        READ_ONLY,
                'gpms-tags':                  READ_ONLY,
                'gpms-criteria-sets':         READ_ONLY,
                'gpms-selection-criteria':    READ_ONLY,
                'gpms-proposal-reviews':      READ_ADD_EDIT,
                'gpms-team-members':          READ_ONLY,
                'gpms-team-decisions':        READ_ONLY,
                'gpms-yearly-roadmap-phases': READ_ONLY,
                'gpms-team-progress-updates': READ_ADD_EDIT,
                'gpms-shared-services':       READ_ONLY,
                'gpms-faq-categories':        READ_ONLY,
            },
        },
        # الطلاب: بوابة الطالب + المشاريع المنشورة (قراءة) + الفرق والمقترحات (قراءة+إضافة بدون تعديل/حذف)
        'GPMS Students': {
            'fk_user_type_id': 2,
            'visible': {
                'gpms-student-portal':      READ_ONLY,
                'gpms-dashboard':           READ_ONLY,
                'gpms-projects-group':      READ_ONLY,
                'gpms-suggested-projects':  READ_ONLY,
                'gpms-executed-projects':   READ_ONLY,
                'gpms-teams-group':         READ_ONLY,
                'gpms-teams':               READ_ADD,       # create-by-student / direct-join / submit-for-approval / withdraw-direct = POST
                'gpms-join-requests':       READ_ADD,
                'gpms-withdrawal-requests': READ_ADD,
                'gpms-proposals-group':     READ_ONLY,
                'gpms-student-suggestions': READ_ADD,
                'gpms-proposals':           READ_ADD,       # create / submit-version = POST
                'gpms-proposal-versions':   READ_ONLY,
                'gpms-guide-group':         READ_ONLY,
                'gpms-journey-steps':       READ_ONLY,
                'gpms-yearly-roadmaps':     READ_ONLY,
                'gpms-settings-group':      READ_ONLY,
                'gpms-faqs':                READ_ONLY,
            },
            'related': {
                'gpms-ums-lookups':           READ_ONLY,
                'gpms-output-types':          READ_ONLY,
                'gpms-project-tracks':        READ_ONLY,
                'gpms-difficulty-levels':     READ_ONLY,
                'gpms-target-sectors':        READ_ONLY,
                'gpms-tags':                  READ_ONLY,
                'gpms-criteria-sets':         READ_ONLY,
                'gpms-selection-criteria':    READ_ONLY,
                'gpms-proposal-reviews':      READ_ONLY,
                'gpms-team-members':          READ_ONLY,
                'gpms-team-decisions':        READ_ONLY,
                'gpms-yearly-roadmap-phases': READ_ONLY,
                'gpms-team-progress-updates': READ_ADD,
                'gpms-shared-services':       READ_ONLY,
                'gpms-ecosystem-nodes':       READ_ONLY,
                'gpms-contact-inquiries':     READ_ADD,
                'gpms-faq-categories':        READ_ONLY,
                'gpms-announcements':         READ_ONLY,
                'gpms-content-pages':         READ_ONLY,
            },
        },
        # المراقبون: قراءة فقط (بلا أي إضافة/تعديل/حذف)
        'GPMS Read Only': {
            'fk_user_type_id': 1,
            'visible': {
                'gpms-dashboard':          READ_ONLY,
                'gpms-projects-group':     READ_ONLY,
                'gpms-suggested-projects': READ_ONLY,
                'gpms-executed-projects':  READ_ONLY,
                'gpms-teams-group':        READ_ONLY,
                'gpms-teams':              READ_ONLY,
                'gpms-proposals-group':    READ_ONLY,
                'gpms-proposals':          READ_ONLY,
                'gpms-guide-group':        READ_ONLY,
                'gpms-journey-steps':      READ_ONLY,
                'gpms-yearly-roadmaps':    READ_ONLY,
                'gpms-settings-group':     READ_ONLY,
                'gpms-faqs':               READ_ONLY,
            },
            'related': {
                'gpms-ums-lookups':           READ_ONLY,
                'gpms-output-types':          READ_ONLY,
                'gpms-project-tracks':        READ_ONLY,
                'gpms-difficulty-levels':     READ_ONLY,
                'gpms-target-sectors':        READ_ONLY,
                'gpms-tags':                  READ_ONLY,
                'gpms-criteria-sets':         READ_ONLY,
                'gpms-selection-criteria':    READ_ONLY,
                'gpms-proposal-versions':     READ_ONLY,
                'gpms-proposal-reviews':      READ_ONLY,
                'gpms-yearly-roadmap-phases': READ_ONLY,
                'gpms-team-progress-updates': READ_ONLY,
                'gpms-shared-services':       READ_ONLY,
                'gpms-ecosystem-nodes':       READ_ONLY,
                'gpms-faq-categories':        READ_ONLY,
            },
        },
    }

    for g_name, cfg in groups_matrix.items():
        grp = CustomGroup.objects.filter(name_en=g_name).first()
        if not grp:
            continue
        grp.fk_user_type_id = cfg['fk_user_type_id']
        grp.is_active = True
        grp.save()

        # إعادة بناء صلاحيات المجموعة بدقة (إزالة أي DELETE=4 متسربة أو صلاحيات قديمة)
        GroupScreenPermission.objects.filter(group_id=grp.id).delete()

        bulk_rows = []
        seen = set()

        for route, ops in cfg['visible'].items():
            for op in ops:
                sp = sp_map.get((route, op))
                if sp and sp.id not in seen:
                    seen.add(sp.id)
                    bulk_rows.append(
                        GroupScreenPermission(
                            group_id=grp.id,
                            fk_screen_permission=sp,
                            is_related=False,
                        )
                    )

        for route, ops in cfg['related'].items():
            for op in ops:
                sp = sp_map.get((route, op))
                if sp and sp.id not in seen:
                    seen.add(sp.id)
                    bulk_rows.append(
                        GroupScreenPermission(
                            group_id=grp.id,
                            fk_screen_permission=sp,
                            is_related=True,
                        )
                    )

        GroupScreenPermission.objects.bulk_create(bulk_rows)

    # ── 6. إزالة عضوية المجموعة القديمة العامة GPMS Users Group (id=1) لمنع تسرب شاشات الإدارة ──
    legacy_group = CustomGroup.objects.filter(name_en='GPMS Users Group').first()
    if legacy_group:
        for u in User.objects.filter(groups=legacy_group):
            u.groups.remove(legacy_group)
        GroupScreenPermission.objects.filter(group_id=legacy_group.id).delete()
        legacy_group.is_active = False
        legacy_group.save()

    print("  Unified GPMS under System 1, cleaned System 3, fixed DELETE=4 leak, and synced Core permissions.")


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('gpms', '0008_seed_gpms_groups_sidebar_screen'),
    ]

    operations = [
        migrations.RunPython(unify_gpms_core_permissions, noop_reverse),
    ]

"""
gpms/migrations/0004_seed_gpms_screens.py

تسجيل شاشات نظام GPMS في جدول Screen الخاص بـ OpenSoftCore
بنفس الطريقة المتبعة في جميع أنظمة الشركة (UMS، البوابة).

هذه الـ migration:
1. تنشئ System سجل لـ GPMS (إن لم يكن موجوداً).
2. تنشئ Screen لكل ViewSet في GPMS.
3. تنشئ ScreenPermission لكل عملية (VIEW/ADD/EDIT/DELETE/EXPORT...).

بعد تطبيق هذه الـ migration، تُدار الصلاحيات من واجهة
إدارة المستخدمين في الكور تماماً مثل بقية الأنظمة.
"""
from django.db import migrations


def seed_gpms_screens(apps, schema_editor):
    System = apps.get_model('screens', 'System')
    Screen = apps.get_model('screens', 'Screen')
    ScreenPermission = apps.get_model('screens', 'ScreenPermission')

    # OperationTypeChoices values (من Django shell)
    VIEW      = 1   # عرض القائمة
    ADD       = 2   # إضافة
    EDIT      = 3   # تعديل
    DETAIL    = 4   # تفاصيل
    EXPORT    = 6   # تصدير
    SELECT    = 10  # اختيار / بحث

    DEFAULT_OPS = [VIEW, ADD, EDIT, DETAIL, EXPORT, SELECT]
    READ_ONLY_OPS = [VIEW, DETAIL, SELECT]

    # ── 1. النظام ──────────────────────────────────────────
    system, _ = System.objects.get_or_create(
        name_en='GPMS',
        defaults={
            'name_ar': 'نظام إدارة مشاريع التخرج',
            'description': 'نظام إدارة مشاريع التخرج الجامعية (GPMS)',
            'is_main': False,
            'icon': 'mdi-school-outline',
            'for_admin': True,
            'for_ministry': True,
            'for_governorate': False,
            'for_directorate': False,
            'for_region': False,
            'for_company': True,
            'for_college': True,
        }
    )

    # ── 2. تعريف الشاشات ──────────────────────────────────
    # كل entry: (name_ar, name_en, view_class, ops, fk_parent_name_en, order)
    # fk_parent_name_en = None → شاشة جذر مباشرة تحت النظام

    SCREEN_DEFS = [
        # ─── إدارة المشاريع ───────────────────────────────────
        ('إدارة المشاريع', 'Projects Management', None, None, None, 1),
        ('المشاريع المقترحة', 'Suggested Projects', 'SuggestedProjectMVS',
            DEFAULT_OPS, 'Projects Management', 1),
        ('المشاريع المنفذة', 'Executed Projects', 'ExecutedProjectMVS',
            DEFAULT_OPS, 'Projects Management', 2),

        # ─── الفرق ────────────────────────────────────────────
        ('إدارة الفرق', 'Teams Management', None, None, None, 2),
        ('الفرق', 'Project Teams', 'ProjectTeamMVS',
            DEFAULT_OPS, 'Teams Management', 1),
        ('أعضاء الفرق', 'Team Members', 'TeamMemberMVS',
            DEFAULT_OPS, 'Teams Management', 2),
        ('طلبات الانضمام', 'Join Requests', 'TeamJoinRequestMVS',
            DEFAULT_OPS, 'Teams Management', 3),
        ('طلبات الانسحاب', 'Withdrawal Requests', 'TeamWithdrawalRequestMVS',
            DEFAULT_OPS, 'Teams Management', 4),
        ('سجل القرارات', 'Decision Log', 'TeamDecisionLogMVS',
            READ_ONLY_OPS, 'Teams Management', 5),

        # ─── المقترحات ────────────────────────────────────────
        ('إدارة المقترحات', 'Proposals Management', None, None, None, 3),
        ('أفكار الطلاب', 'Student Suggestions', 'StudentSuggestionMVS',
            DEFAULT_OPS, 'Proposals Management', 1),
        ('مقترحات المشاريع', 'Student Proposals', 'StudentProposalMVS',
            DEFAULT_OPS, 'Proposals Management', 2),
        ('إصدارات المقترحات', 'Proposal Versions', 'ProposalVersionMVS',
            READ_ONLY_OPS, 'Proposals Management', 3),
        ('مراجعات المقترحات', 'Proposal Reviews', 'ProposalReviewMVS',
            DEFAULT_OPS, 'Proposals Management', 4),

        # ─── التقييم ──────────────────────────────────────────
        ('التقييم والإرشاد', 'Evaluation', None, None, None, 4),
        ('خطوات الرحلة الأكاديمية', 'Journey Steps', 'JourneyStepMVS',
            DEFAULT_OPS, 'Evaluation', 1),
        ('مجموعات المعايير', 'Criteria Sets', 'CriteriaSetMVS',
            DEFAULT_OPS, 'Evaluation', 2),
        ('معايير الاختيار', 'Selection Criteria', 'SelectionCriterionMVS',
            DEFAULT_OPS, 'Evaluation', 3),

        # ─── الخارطة الزمنية ──────────────────────────────────
        ('الخارطة الزمنية', 'Roadmap', None, None, None, 5),
        ('قوالب الخارطة', 'Roadmap Templates', 'RoadmapTemplateMVS',
            DEFAULT_OPS, 'Roadmap', 1),
        ('مراحل الخارطة الرئيسية', 'Master Roadmap Phases', 'MasterRoadmapPhaseMVS',
            DEFAULT_OPS, 'Roadmap', 2),
        ('الخارطة السنوية', 'Yearly Roadmap', 'YearlyRoadmapMVS',
            DEFAULT_OPS, 'Roadmap', 3),
        ('مراحل الخارطة السنوية', 'Yearly Roadmap Phases', 'YearlyRoadmapPhaseMVS',
            DEFAULT_OPS, 'Roadmap', 4),
        ('تحديثات تقدم الفريق', 'Team Progress Updates', 'TeamProgressUpdateMVS',
            DEFAULT_OPS, 'Roadmap', 5),
        ('الخدمات المشتركة', 'Shared Services', 'SharedServiceMVS',
            DEFAULT_OPS, 'Roadmap', 6),

        # ─── التصنيفات ────────────────────────────────────────
        ('التصنيفات والإعدادات', 'Classifications', None, None, None, 6),
        ('أنواع المخرجات', 'Output Types', 'OutputTypeMVS',
            DEFAULT_OPS, 'Classifications', 1),
        ('مسارات المشاريع', 'Project Tracks', 'ProjectTrackMVS',
            DEFAULT_OPS, 'Classifications', 2),
        ('تخصصات المسارات', 'Track Specializations', 'ProjectTrackSpecializationMVS',
            DEFAULT_OPS, 'Classifications', 3),
        ('مستويات الصعوبة', 'Difficulty Levels', 'DifficultyLevelMVS',
            DEFAULT_OPS, 'Classifications', 4),
        ('القطاعات المستهدفة', 'Target Sectors', 'TargetSectorMVS',
            DEFAULT_OPS, 'Classifications', 5),
        ('الوسوم', 'Tags', 'TagMVS',
            DEFAULT_OPS, 'Classifications', 6),

        # ─── المحتوى والإعدادات ───────────────────────────────
        ('المحتوى والإعدادات', 'Content & Settings', None, None, None, 7),
        ('تصنيفات الأسئلة الشائعة', 'FAQ Categories', 'FAQCategoryMVS',
            DEFAULT_OPS, 'Content & Settings', 1),
        ('الأسئلة الشائعة', 'FAQ', 'FAQMVS',
            DEFAULT_OPS, 'Content & Settings', 2),
        ('صفحات المحتوى', 'Content Pages', 'ContentPageMVS',
            DEFAULT_OPS, 'Content & Settings', 3),
        ('الإعلانات', 'Announcements', 'AnnouncementMVS',
            DEFAULT_OPS, 'Content & Settings', 4),
        ('إعدادات النظام', 'System Settings', 'SystemSettingMVS',
            DEFAULT_OPS, 'Content & Settings', 5),
        ('الاستفسارات', 'Contact Inquiries', 'ContactInquiryMVS',
            DEFAULT_OPS, 'Content & Settings', 6),
        ('سجل الأحداث', 'Audit Log', 'AuditLogMVS',
            READ_ONLY_OPS, 'Content & Settings', 7),
        ('العقد المؤسسي', 'Ecosystem Nodes', 'EcosystemNodeMVS',
            DEFAULT_OPS, 'Content & Settings', 8),

        # ─── إدارة الأدوار ────────────────────────────────────
        ('إدارة الأدوار', 'Roles Management', None, None, None, 8),
        ('تعيينات الأدوار', 'User Role Assignments', 'UserRoleAssignmentMVS',
            DEFAULT_OPS, 'Roles Management', 1),
    ]

    # ── 3. إنشاء الشاشات ──────────────────────────────────
    # أولاً: الشاشات الجذر (بدون parent)
    screen_map = {}  # name_en → Screen instance

    for name_ar, name_en, view_class, ops, parent_name_en, order in SCREEN_DEFS:
        if parent_name_en is not None:
            continue  # سنعالجها في الدورة الثانية

        if view_class:
            screen, _ = Screen.objects.get_or_create(
                view=view_class,
                defaults={
                    'fk_default_system': system,
                    'name_ar': name_ar,
                    'name_en': name_en,
                    'screen_type': 3,  # SIDEBAR_NO_LINK
                    'is_active': True,
                    'for_company': True,
                    'for_college': True,
                    'order_in_default_system': order,
                    'type_of_main_system': 'university',
                }
            )
        else:
            screen, _ = Screen.objects.get_or_create(
                name_en=name_en,
                fk_default_system=system,
                defaults={
                    'name_ar': name_ar,
                    'screen_type': 3,  # SIDEBAR_NO_LINK
                    'is_active': True,
                    'for_company': True,
                    'for_college': True,
                    'order_in_default_system': order,
                    'type_of_main_system': 'university',
                    'view': None,
                }
            )

        screen_map[name_en] = screen

    # ثانياً: الشاشات الفرعية
    for name_ar, name_en, view_class, ops, parent_name_en, order in SCREEN_DEFS:
        if parent_name_en is None:
            continue

        parent = screen_map.get(parent_name_en)
        if not parent:
            continue

        defaults = {
            'fk_default_system': system,
            'fk_parent_screen': parent,
            'name_ar': name_ar,
            'name_en': name_en,
            'screen_type': 1,  # SIDEBAR_WITH_LINK
            'is_active': True,
            'for_company': True,
            'for_college': True,
            'order_in_default_system': order,
            'type_of_main_system': 'university',
        }
        if view_class:
            # البحث بحقل view الفريد أولاً لتفادي UNIQUE constraint failed: screens_screen.view
            screen, _ = Screen.objects.get_or_create(
                view=view_class,
                defaults=defaults,
            )
        else:
            screen, _ = Screen.objects.get_or_create(
                name_en=name_en,
                fk_default_system=system,
                fk_parent_screen=parent,
                defaults=defaults,
            )
        screen_map[name_en] = screen

        # ── 4. إنشاء ScreenPermission لكل عملية ────────────
        if ops:
            for op in ops:
                ScreenPermission.objects.get_or_create(
                    fk_screen=screen,
                    operation_type=op,
                )


def remove_gpms_screens(apps, schema_editor):
    """عكس الـ migration — حذف شاشات GPMS فقط"""
    System = apps.get_model('screens', 'System')
    sys = System.objects.filter(name_en='GPMS').first()
    if sys:
        # ScreenPermission تُحذف cascade مع Screen
        apps.get_model('screens', 'Screen').objects.filter(
            fk_default_system=sys
        ).delete()
        sys.delete()


class Migration(migrations.Migration):

    dependencies = [
        ('gpms', '0003_p1_p2_p3_p4_flexibility'),
        ('screens', '__first__'),
    ]

    operations = [
        migrations.RunPython(seed_gpms_screens, remove_gpms_screens),
    ]


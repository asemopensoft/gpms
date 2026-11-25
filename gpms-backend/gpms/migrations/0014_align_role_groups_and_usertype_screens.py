"""
gpms/migrations/0014_align_role_groups_and_usertype_screens.py

تصحيح المجموعات (الأدوار) وأنواع المستخدمين والشاشات التي تظهر لكل دور حسب اختصاصه:
1. تحويل الشاشات الفرعية/البرمجية غير المستقلة (أعضاء الفرق، سجل قرارات الفرق، نسخ ومراجعات البروبوزل،
   معايير الاختيار والمفاضلة، قوالب خارطة التطور، الخدمات والموارد المشتركة، وشاشات النظام 2 المكررة)
   إلى screen_type=2 (PROCESS) مع ربطها الكامل عبر RelatedScreenPermission بالشاشات الرئيسية.
2. نقل شاشة «الأسئلة الشائعة» (gpms-faqs) تحت «الإرشاد والتقييم الأكاديمي» (gpms-guide-group)
   حتى يكون مجلد «إعدادات المنظومة والتدقيق» مخصصاً حصرياً للإدارة العليا والتدقيق ولا يظهر للطلاب أو المشرفين أو رؤساء الأقسام.
3. تنظيف UserTypeScreens لكل نوع مستخدم (طالب، مدرس، موظف، ولي أمر، عام) بحيث يحتوي فقط على
   شاشات الواجهة الفعلية الخاصة بهذا الدور بدون أي شاشات خلفية مساندة (PROCESS).
4. حذف المجموعة القديمة غير المفعلة (مجموعة مستخدمي منظومة GPMS - ID=1) وضبط صلاحيات وشاشات
   المجموعات السبع الرسمية بدقة حسب دور كل مجموعة.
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


# الشاشات الفرعية/المساندة التي لا تمثل صفحة مستقلة في القائمة الجانبية (screen_type=2 PROCESS)
PROCESS_ROUTES_WITH_PARENTS = {
    # شاشات مساندة لإدارة الفرق
    'gpms-team-members':            'gpms-teams-group',
    'gpms-team-decisions':          'gpms-teams-group',
    # شاشات مساندة للمقترحات والبروبوزل
    'gpms-proposal-versions':       'gpms-proposals-group',
    'gpms-proposal-reviews':        'gpms-proposals-group',
    # شاشات مساندة للإرشاد والتقييم والخارطة السنوية
    'gpms-selection-criteria':      'gpms-guide-group',
    'gpms-roadmap-templates':       'gpms-guide-group',
    'gpms-master-roadmap-phases':   'gpms-guide-group',
    'gpms-yearly-roadmap-phases':   'gpms-guide-group',
    'gpms-team-progress-updates':   'gpms-guide-group',
    'gpms-shared-services':         'gpms-guide-group',
    # شاشات مساندة للتصنيفات
    'gpms-track-specializations':   'gpms-classifications-group',
    # شاشات مساندة للإعدادات والبوابة
    'gpms-faq-categories':          'gpms-settings-group',
    'gpms-content-pages':           'gpms-settings-group',
    'gpms-announcements':           'gpms-settings-group',
    'gpms-contact-inquiries':       'gpms-settings-group',
    'gpms-ecosystem-nodes':         'gpms-settings-group',
    'gpms-user-role-assignments':   'gpms-settings-group',
    'gpms-ums-lookups':             'gpms-settings-group',
}

# ربط الشاشات الرئيسية بالشاشات المساندة والمرجعية عبر RelatedScreenPermission
# بحيث تعمل جميع طلبات الـ API داخل الشاشة تلقائياً دون الحاجة لإظهار الشاشة المساندة في القائمة أو في نوع المستخدم
RELATED_SCREEN_LINKS = {
    'gpms-dashboard': [
        'gpms-suggested-projects', 'gpms-executed-projects', 'gpms-teams',
        'gpms-proposals', 'gpms-yearly-roadmaps', 'gpms-announcements',
        'gpms-ums-lookups',
    ],
    'gpms-student-portal': [
        'gpms-suggested-projects', 'gpms-executed-projects', 'gpms-output-types',
        'gpms-project-tracks', 'gpms-difficulty-levels', 'gpms-target-sectors',
        'gpms-tags', 'gpms-ecosystem-nodes', 'gpms-shared-services',
        'gpms-contact-inquiries', 'gpms-announcements', 'gpms-content-pages',
        'gpms-faqs', 'gpms-faq-categories', 'gpms-ums-lookups',
    ],
    'gpms-suggested-projects': [
        'gpms-output-types', 'gpms-project-tracks', 'gpms-track-specializations',
        'gpms-difficulty-levels', 'gpms-target-sectors', 'gpms-tags',
        'gpms-ums-lookups',
    ],
    'gpms-executed-projects': [
        'gpms-output-types', 'gpms-project-tracks', 'gpms-teams',
        'gpms-ums-lookups',
    ],
    'gpms-teams': [
        'gpms-team-members', 'gpms-join-requests', 'gpms-withdrawal-requests',
        'gpms-team-decisions', 'gpms-suggested-projects', 'gpms-ums-lookups',
    ],
    'gpms-join-requests': [
        'gpms-teams', 'gpms-team-members', 'gpms-withdrawal-requests',
        'gpms-team-decisions', 'gpms-ums-lookups',
    ],
    'gpms-withdrawal-requests': [
        'gpms-teams', 'gpms-team-members', 'gpms-join-requests',
        'gpms-team-decisions', 'gpms-ums-lookups',
    ],
    'gpms-student-suggestions': [
        'gpms-output-types', 'gpms-project-tracks', 'gpms-difficulty-levels',
        'gpms-target-sectors', 'gpms-suggested-projects', 'gpms-ums-lookups',
    ],
    'gpms-proposals': [
        'gpms-proposal-versions', 'gpms-proposal-reviews', 'gpms-criteria-sets',
        'gpms-selection-criteria', 'gpms-teams', 'gpms-team-members',
        'gpms-output-types', 'gpms-project-tracks', 'gpms-ums-lookups',
    ],
    'gpms-journey-steps': [
        'gpms-output-types', 'gpms-project-tracks',
    ],
    'gpms-criteria-sets': [
        'gpms-selection-criteria', 'gpms-output-types', 'gpms-project-tracks',
        'gpms-ums-lookups',
    ],
    'gpms-yearly-roadmaps': [
        'gpms-roadmap-templates', 'gpms-master-roadmap-phases',
        'gpms-yearly-roadmap-phases', 'gpms-team-progress-updates',
        'gpms-teams', 'gpms-output-types', 'gpms-project-tracks',
        'gpms-ums-lookups',
    ],
    'gpms-faqs': [
        'gpms-faq-categories',
    ],
    'gpms-project-tracks': [
        'gpms-track-specializations', 'gpms-ums-lookups',
    ],
    'gpms-users': [
        'gpms-groups', 'gpms-user-types', 'gpms-user-role-assignments',
        'users', 'user-type', 'groups', 'gpms-ums-lookups',
    ],
    'gpms-groups': [
        'gpms-user-types', 'gpms-users', 'users', 'user-type', 'groups',
    ],
    'gpms-user-types': [
        'gpms-groups', 'gpms-users', 'users', 'user-type', 'groups',
    ],
}

# الشاشات المسموحة لكل نوع مستخدم (UserTypeScreens) — شاشات واجهة حقيقية فقط بدون أي شاشة PROCESS
USERTYPE_ALLOWED_ROUTES = {
    # 1: عام (المراقبون / الحسابات العامة)
    1: [
        'gpms-dashboard',
        'gpms-projects-group', 'gpms-suggested-projects', 'gpms-executed-projects',
        'gpms-teams-group', 'gpms-teams',
        'gpms-proposals-group', 'gpms-proposals',
        'gpms-guide-group', 'gpms-journey-steps', 'gpms-yearly-roadmaps', 'gpms-faqs',
    ],
    # 2: طالب (شاشات الطالب الأكاديمية فقط — دون لوحة التحكم الإدارية)
    2: [
        'gpms-student-portal',
        'gpms-projects-group', 'gpms-suggested-projects', 'gpms-executed-projects',
        'gpms-teams-group', 'gpms-teams', 'gpms-join-requests', 'gpms-withdrawal-requests',
        'gpms-proposals-group', 'gpms-student-suggestions', 'gpms-proposals',
        'gpms-guide-group', 'gpms-journey-steps', 'gpms-yearly-roadmaps', 'gpms-faqs',
    ],
    # 3: موظف (الموظفون الإداريون والأكاديميون: منسق، مدير جامعة، رئيس قسم، مدخل بيانات)
    3: [
        'gpms-dashboard', 'gpms-student-portal',
        'gpms-projects-group', 'gpms-suggested-projects', 'gpms-executed-projects',
        'gpms-teams-group', 'gpms-teams', 'gpms-join-requests', 'gpms-withdrawal-requests',
        'gpms-proposals-group', 'gpms-student-suggestions', 'gpms-proposals',
        'gpms-guide-group', 'gpms-journey-steps', 'gpms-criteria-sets', 'gpms-yearly-roadmaps', 'gpms-faqs',
        'gpms-classifications-group', 'gpms-output-types', 'gpms-project-tracks',
        'gpms-difficulty-levels', 'gpms-target-sectors', 'gpms-tags',
        'gpms-settings-group', 'gpms-users', 'gpms-groups', 'gpms-user-types',
        'gpms-system-settings', 'gpms-audit-logs',
        'users', 'user-type', 'groups',
    ],
    # 4: ولي أمر (شاشات الاطلاع العامة فقط)
    4: [
        'gpms-student-portal',
        'gpms-projects-group', 'gpms-executed-projects',
        'gpms-guide-group', 'gpms-journey-steps', 'gpms-faqs',
    ],
    # 5: مدرس / عضو هيئة تدريس (المشرف الأكاديمي)
    5: [
        'gpms-dashboard',
        'gpms-projects-group', 'gpms-suggested-projects', 'gpms-executed-projects',
        'gpms-teams-group', 'gpms-teams',
        'gpms-proposals-group', 'gpms-student-suggestions', 'gpms-proposals',
        'gpms-guide-group', 'gpms-journey-steps', 'gpms-criteria-sets', 'gpms-yearly-roadmaps', 'gpms-faqs',
    ],
}

# مصفوفة المجموعات السبع الرسمية وصلاحيات كل دور
GROUPS_MATRIX = {
    # 1. مديرو GPMS (منسق المشاريع المركزي / مدير النظام)
    'GPMS Administrators': {
        'name_ar': 'مجموعة مديري GPMS',
        'fk_user_type_id': 3,
        'for_manager': False,
        'visible': {
            'gpms-dashboard':             FULL_CRUD,
            'gpms-student-portal':        FULL_CRUD,
            'gpms-projects-group':        READ_ONLY,
            'gpms-suggested-projects':    FULL_CRUD,
            'gpms-executed-projects':     FULL_CRUD,
            'gpms-teams-group':           READ_ONLY,
            'gpms-teams':                 FULL_CRUD,
            'gpms-join-requests':         FULL_CRUD,
            'gpms-withdrawal-requests':   FULL_CRUD,
            'gpms-proposals-group':       READ_ONLY,
            'gpms-student-suggestions':   FULL_CRUD,
            'gpms-proposals':             FULL_CRUD,
            'gpms-guide-group':           READ_ONLY,
            'gpms-journey-steps':         FULL_CRUD,
            'gpms-criteria-sets':         FULL_CRUD,
            'gpms-yearly-roadmaps':       FULL_CRUD,
            'gpms-faqs':                  FULL_CRUD,
            'gpms-classifications-group': READ_ONLY,
            'gpms-output-types':          FULL_CRUD,
            'gpms-project-tracks':        FULL_CRUD,
            'gpms-difficulty-levels':     FULL_CRUD,
            'gpms-target-sectors':        FULL_CRUD,
            'gpms-tags':                  FULL_CRUD,
            'gpms-settings-group':        READ_ONLY,
            'gpms-users':                 FULL_CRUD,
            'gpms-groups':                FULL_CRUD,
            'gpms-user-types':            FULL_CRUD,
            'gpms-system-settings':       FULL_CRUD,
            'gpms-audit-logs':            READ_ONLY,
        },
        'related': {
            route: FULL_CRUD for route in list(PROCESS_ROUTES_WITH_PARENTS.keys()) + ['users', 'user-type', 'groups']
        },
    },

    # 2. مديرو الجامعات (مسؤول الجامعة)
    'GPMS University Admins': {
        'name_ar': 'مجموعة مديري الجامعات',
        'fk_user_type_id': 3,
        'for_manager': False,
        'visible': {
            'gpms-dashboard':           READ_ONLY,
            'gpms-projects-group':      READ_ONLY,
            'gpms-suggested-projects':  READ_ADD_EDIT,
            'gpms-executed-projects':   READ_ONLY,
            'gpms-teams-group':         READ_ONLY,
            'gpms-teams':               READ_ADD_EDIT,
            'gpms-join-requests':       READ_ADD_EDIT,
            'gpms-withdrawal-requests': READ_ADD_EDIT,
            'gpms-proposals-group':     READ_ONLY,
            'gpms-student-suggestions': READ_ADD_EDIT,
            'gpms-proposals':           READ_ONLY,
            'gpms-guide-group':         READ_ONLY,
            'gpms-journey-steps':       READ_ONLY,
            'gpms-criteria-sets':       READ_ADD_EDIT,
            'gpms-yearly-roadmaps':     READ_ADD_EDIT,
            'gpms-faqs':                READ_ONLY,
            'gpms-settings-group':      READ_ONLY,
            'gpms-audit-logs':          READ_ONLY,
        },
        'related': {
            'gpms-ums-lookups':           READ_ONLY,
            'gpms-output-types':          READ_ONLY,
            'gpms-project-tracks':        READ_ONLY,
            'gpms-difficulty-levels':     READ_ONLY,
            'gpms-target-sectors':        READ_ONLY,
            'gpms-tags':                  READ_ONLY,
            'gpms-team-members':          READ_ADD_EDIT,
            'gpms-team-decisions':        READ_ONLY,
            'gpms-proposal-versions':     READ_ONLY,
            'gpms-proposal-reviews':      READ_ONLY,
            'gpms-selection-criteria':    READ_ADD_EDIT,
            'gpms-roadmap-templates':     READ_ONLY,
            'gpms-master-roadmap-phases': READ_ONLY,
            'gpms-yearly-roadmap-phases': READ_ADD_EDIT,
            'gpms-team-progress-updates': READ_ADD_EDIT,
            'gpms-shared-services':       READ_ONLY,
            'gpms-ecosystem-nodes':       READ_ONLY,
            'gpms-contact-inquiries':     READ_ADD_EDIT,
            'gpms-faq-categories':        READ_ONLY,
            'gpms-announcements':         READ_ONLY,
        },
    },

    # 3. رؤساء الأقسام (اعتماد الفرق والأفكار والبروبوزل ومعايير التقييم)
    'GPMS Department Heads': {
        'name_ar': 'مجموعة رؤساء الأقسام',
        'fk_user_type_id': 3,
        'for_manager': False,
        'visible': {
            'gpms-dashboard':           READ_ONLY,
            'gpms-projects-group':      READ_ONLY,
            'gpms-suggested-projects':  READ_ONLY,
            'gpms-executed-projects':   READ_ONLY,
            'gpms-teams-group':         READ_ONLY,
            'gpms-teams':               READ_ADD_EDIT,
            'gpms-join-requests':       READ_ADD_EDIT,
            'gpms-withdrawal-requests': READ_ADD_EDIT,
            'gpms-proposals-group':     READ_ONLY,
            'gpms-student-suggestions': READ_ADD_EDIT,
            'gpms-proposals':           READ_ADD_EDIT,
            'gpms-guide-group':         READ_ONLY,
            'gpms-journey-steps':       READ_ONLY,
            'gpms-criteria-sets':       READ_ADD_EDIT,
            'gpms-yearly-roadmaps':     READ_ONLY,
            'gpms-faqs':                READ_ONLY,
        },
        'related': {
            'gpms-ums-lookups':           READ_ONLY,
            'gpms-output-types':          READ_ONLY,
            'gpms-project-tracks':        READ_ONLY,
            'gpms-difficulty-levels':     READ_ONLY,
            'gpms-target-sectors':        READ_ONLY,
            'gpms-tags':                  READ_ONLY,
            'gpms-team-members':          READ_ONLY,
            'gpms-team-decisions':        READ_ONLY,
            'gpms-proposal-versions':     READ_ONLY,
            'gpms-proposal-reviews':      READ_ADD_EDIT,
            'gpms-selection-criteria':    READ_ADD_EDIT,
            'gpms-roadmap-templates':     READ_ONLY,
            'gpms-master-roadmap-phases': READ_ONLY,
            'gpms-yearly-roadmap-phases': READ_ONLY,
            'gpms-team-progress-updates': READ_ADD_EDIT,
            'gpms-shared-services':       READ_ONLY,
            'gpms-ecosystem-nodes':       READ_ONLY,
            'gpms-faq-categories':        READ_ONLY,
            'gpms-announcements':         READ_ONLY,
        },
    },

    # 4. المشرفون الأكاديميون (متابعة الفرق ومراجعة البروبوزل وتقدم المراحل)
    'GPMS Supervisors': {
        'name_ar': 'مجموعة المشرفين الأكاديميين',
        'fk_user_type_id': 5,
        'for_manager': False,
        'visible': {
            'gpms-dashboard':           READ_ONLY,
            'gpms-projects-group':      READ_ONLY,
            'gpms-suggested-projects':  READ_ONLY,
            'gpms-executed-projects':   READ_ONLY,
            'gpms-teams-group':         READ_ONLY,
            'gpms-teams':               READ_ONLY,
            'gpms-proposals-group':     READ_ONLY,
            'gpms-student-suggestions': READ_ONLY,
            'gpms-proposals':           READ_ADD_EDIT,
            'gpms-guide-group':         READ_ONLY,
            'gpms-journey-steps':       READ_ONLY,
            'gpms-criteria-sets':       READ_ONLY,
            'gpms-yearly-roadmaps':     READ_ONLY,
            'gpms-faqs':                READ_ONLY,
        },
        'related': {
            'gpms-ums-lookups':           READ_ONLY,
            'gpms-output-types':          READ_ONLY,
            'gpms-project-tracks':        READ_ONLY,
            'gpms-difficulty-levels':     READ_ONLY,
            'gpms-target-sectors':        READ_ONLY,
            'gpms-tags':                  READ_ONLY,
            'gpms-selection-criteria':    READ_ONLY,
            'gpms-proposal-versions':     READ_ONLY,
            'gpms-proposal-reviews':      READ_ADD_EDIT,
            'gpms-team-members':          READ_ONLY,
            'gpms-team-decisions':        READ_ONLY,
            'gpms-roadmap-templates':     READ_ONLY,
            'gpms-master-roadmap-phases': READ_ONLY,
            'gpms-yearly-roadmap-phases': READ_ONLY,
            'gpms-team-progress-updates': READ_ADD_EDIT,
            'gpms-shared-services':       READ_ONLY,
            'gpms-faq-categories':        READ_ONLY,
            'gpms-announcements':         READ_ONLY,
        },
    },

    # 5. مدخلو البيانات (إدخال وتحديث المشاريع والتصنيفات والإرشاد والأسئلة الشائعة)
    'GPMS Data Entry': {
        'name_ar': 'مجموعة مدخلي البيانات',
        'fk_user_type_id': 3,
        'for_manager': False,
        'visible': {
            'gpms-dashboard':             READ_ONLY,
            'gpms-projects-group':        READ_ONLY,
            'gpms-suggested-projects':    READ_ADD_EDIT,
            'gpms-executed-projects':     READ_ADD_EDIT,
            'gpms-guide-group':           READ_ONLY,
            'gpms-journey-steps':         READ_ADD_EDIT,
            'gpms-criteria-sets':         READ_ADD_EDIT,
            'gpms-yearly-roadmaps':       READ_ADD_EDIT,
            'gpms-faqs':                  READ_ADD_EDIT,
            'gpms-classifications-group': READ_ONLY,
            'gpms-output-types':          READ_ADD_EDIT,
            'gpms-project-tracks':        READ_ADD_EDIT,
            'gpms-difficulty-levels':     READ_ADD_EDIT,
            'gpms-target-sectors':        READ_ADD_EDIT,
            'gpms-tags':                  READ_ADD_EDIT,
        },
        'related': {
            'gpms-ums-lookups':             READ_ONLY,
            'gpms-selection-criteria':      READ_ADD_EDIT,
            'gpms-roadmap-templates':       READ_ADD_EDIT,
            'gpms-master-roadmap-phases':   READ_ADD_EDIT,
            'gpms-yearly-roadmap-phases':   READ_ADD_EDIT,
            'gpms-shared-services':         READ_ADD_EDIT,
            'gpms-track-specializations':   READ_ADD_EDIT,
            'gpms-faq-categories':          READ_ADD_EDIT,
            'gpms-content-pages':           READ_ADD_EDIT,
            'gpms-announcements':           READ_ADD_EDIT,
            'gpms-ecosystem-nodes':         READ_ADD_EDIT,
            'gpms-team-progress-updates':   READ_ONLY,
            'gpms-teams':                   READ_ONLY,
            'gpms-team-members':            READ_ONLY,
        },
    },

    # 6. الطلاب (بوابة الطالب، المشاريع، الفرق، طلبات الانضمام/الانسحاب، أفكار الطلاب، البروبوزل، الإرشاد)
    'GPMS Students': {
        'name_ar': 'مجموعة الطلاب',
        'fk_user_type_id': 2,
        'for_manager': False,
        'visible': {
            'gpms-student-portal':      READ_ONLY,
            'gpms-projects-group':      READ_ONLY,
            'gpms-suggested-projects':  READ_ONLY,
            'gpms-executed-projects':   READ_ONLY,
            'gpms-teams-group':         READ_ONLY,
            'gpms-teams':               READ_ADD,
            'gpms-join-requests':       READ_ADD,
            'gpms-withdrawal-requests': READ_ADD,
            'gpms-proposals-group':     READ_ONLY,
            'gpms-student-suggestions': READ_ADD,
            'gpms-proposals':           READ_ADD,
            'gpms-guide-group':         READ_ONLY,
            'gpms-journey-steps':       READ_ONLY,
            'gpms-yearly-roadmaps':     READ_ONLY,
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
            'gpms-proposal-versions':     READ_ADD,
            'gpms-proposal-reviews':      READ_ONLY,
            'gpms-team-members':          READ_ONLY,
            'gpms-team-decisions':        READ_ONLY,
            'gpms-roadmap-templates':     READ_ONLY,
            'gpms-master-roadmap-phases': READ_ONLY,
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

    # 7. المراقبون (قراءة فقط)
    'GPMS Read Only': {
        'name_ar': 'مجموعة المراقبين (قراءة فقط)',
        'fk_user_type_id': 1,
        'for_manager': False,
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
            'gpms-team-members':          READ_ONLY,
            'gpms-team-decisions':        READ_ONLY,
            'gpms-roadmap-templates':     READ_ONLY,
            'gpms-master-roadmap-phases': READ_ONLY,
            'gpms-yearly-roadmap-phases': READ_ONLY,
            'gpms-team-progress-updates': READ_ONLY,
            'gpms-shared-services':       READ_ONLY,
            'gpms-ecosystem-nodes':       READ_ONLY,
            'gpms-faq-categories':        READ_ONLY,
            'gpms-announcements':         READ_ONLY,
        },
    },
}


def align_role_groups_and_usertype_screens(apps, schema_editor):
    Screen = apps.get_model('screens', 'Screen')
    ScreenPermission = apps.get_model('screens', 'ScreenPermission')
    GroupScreenPermission = apps.get_model('screens', 'GroupScreenPermission')
    RelatedScreenPermission = apps.get_model('screens', 'RelatedScreenPermission')
    UserTypeScreens = apps.get_model('screens', 'UserTypeScreens')
    CustomGroup = apps.get_model('usermanager', 'CustomGroup')
    User = apps.get_model('usermanager', 'User')

    screens_by_route = {
        sc.route: sc
        for sc in Screen.objects.filter(is_deleted=False)
        if sc.route
    }

    # ── 1. نقل «الأسئلة الشائعة» (gpms-faqs) تحت «الإرشاد والتقييم الأكاديمي» (gpms-guide-group) ──
    guide_parent = screens_by_route.get('gpms-guide-group')
    faqs_sc = screens_by_route.get('gpms-faqs')
    if guide_parent and faqs_sc:
        faqs_sc.fk_parent_screen = guide_parent
        faqs_sc.screen_type = 1
        faqs_sc.order_in_default_system = 5
        faqs_sc.save()

    # ── 2. تحويل الشاشات الفرعية/المساندة إلى screen_type=2 (PROCESS) حتى لا تظهر كروابط مكررة/مكسورة ──
    for proc_route, parent_route in PROCESS_ROUTES_WITH_PARENTS.items():
        sc = screens_by_route.get(proc_route)
        parent_sc = screens_by_route.get(parent_route)
        if sc:
            if parent_sc:
                sc.fk_parent_screen = parent_sc
            sc.screen_type = 2  # PROCESS
            sc.save()

    # كما نحول شاشات النظام 2 المساعدة (users, user-type, groups) إلى screen_type=2 (PROCESS)
    for sys2_route in ('users', 'user-type', 'groups'):
        sc = screens_by_route.get(sys2_route)
        if sc:
            sc.screen_type = 2
            sc.save()

    # ── 3. ضمان وجود ScreenPermission لجميع العمليات [1, 2, 3, 4, 6, 10] ──
    sp_map = {}
    for route, sc in screens_by_route.items():
        for op in FULL_CRUD:
            sp, _ = ScreenPermission.objects.get_or_create(
                fk_screen=sc,
                operation_type=op,
            )
            sp_map[(route, op)] = sp

    # ── 4. إعادة بناء RelatedScreenPermission بصلاحيات القراءة فقط (VIEW -> VIEW/SELECT) لشاشات GPMS فقط ──
    # نحذف فقط روابط الشاشات التابعة لـ GPMS حتى لا نمس شاشات UMS عند دمج التطبيق داخل نظام الجامعة!
    gpms_screen_ids = [sc.id for sc in screens_by_route.values() if getattr(sc, 'route', '') and str(sc.route).startswith('gpms-')]
    if gpms_screen_ids:
        gpms_sp_ids = list(ScreenPermission.objects.filter(fk_screen_id__in=gpms_screen_ids).values_list('id', flat=True))
        if gpms_sp_ids:
            RelatedScreenPermission.objects.filter(fk_screen_permission_id__in=gpms_sp_ids).delete()
    rel_rows = []
    rel_seen = set()
    for parent_route, child_routes in RELATED_SCREEN_LINKS.items():
        for child_route in child_routes:
            # ربط VIEW على الأب بـ VIEW و SELECT على الابن فقط (للقوائم المنسدلة والاطلاع المرجعي)
            parent_view_sp = sp_map.get((parent_route, VIEW))
            if parent_view_sp:
                for child_op in (VIEW, SELECT):
                    child_sp = sp_map.get((child_route, child_op))
                    if child_sp and (parent_view_sp.id, child_sp.id) not in rel_seen:
                        rel_seen.add((parent_view_sp.id, child_sp.id))
                        rel_rows.append(
                            RelatedScreenPermission(
                                fk_screen_permission=parent_view_sp,
                                fk_related_permission=child_sp,
                            )
                        )
    RelatedScreenPermission.objects.bulk_create(rel_rows, ignore_conflicts=True)

    # ── 5. تنظيف وإعادة بناء UserTypeScreens لشاشات GPMS فقط (دون المساس بشاشات UMS الأخرى) ──
    if gpms_screen_ids:
        UserTypeScreens.objects.filter(fk_screen_id__in=gpms_screen_ids).delete()
    uts_rows = []
    for ut_id, allowed_routes in USERTYPE_ALLOWED_ROUTES.items():
        seen_sc_ids = set()
        for route in allowed_routes:
            sc = screens_by_route.get(route)
            if sc and sc.id not in seen_sc_ids:
                seen_sc_ids.add(sc.id)
                if not UserTypeScreens.objects.filter(user_type_id=ut_id, fk_screen=sc).exists():
                    uts_rows.append(UserTypeScreens(user_type_id=ut_id, fk_screen=sc))
    if uts_rows:
        UserTypeScreens.objects.bulk_create(uts_rows, ignore_conflicts=True)

    # ── 6. حذف المجموعة القديمة غير المفعلة (مجموعة مستخدمي منظومة GPMS - GPMS Users Group) ──
    legacy_group = CustomGroup.objects.filter(name_en='GPMS Users Group').first()
    if legacy_group:
        for u in User.objects.filter(groups=legacy_group):
            u.groups.remove(legacy_group)
        GroupScreenPermission.objects.filter(group_id=legacy_group.id).delete()
        legacy_group.delete()

    # ── 7. ضبط المجموعات السبع الرسمية وصلاحياتها ──
    for g_name_en, cfg in GROUPS_MATRIX.items():
        grp = CustomGroup.objects.filter(name_en=g_name_en).first()
        if not grp:
            continue
        grp.name_ar = cfg['name_ar']
        grp.fk_user_type_id = cfg['fk_user_type_id']
        grp.for_manager = cfg['for_manager']
        grp.is_active = True
        grp.is_deleted = False
        grp.save()

        GroupScreenPermission.objects.filter(group_id=grp.id).delete()
        gsp_rows = []
        seen_sp_ids = set()

        for route, ops in cfg['visible'].items():
            for op in ops:
                sp = sp_map.get((route, op))
                if sp and sp.id not in seen_sp_ids:
                    seen_sp_ids.add(sp.id)
                    gsp_rows.append(
                        GroupScreenPermission(
                            group_id=grp.id,
                            fk_screen_permission=sp,
                            is_related=False,
                        )
                    )

        for route, ops in cfg['related'].items():
            for op in ops:
                sp = sp_map.get((route, op))
                if sp and sp.id not in seen_sp_ids:
                    seen_sp_ids.add(sp.id)
                    gsp_rows.append(
                        GroupScreenPermission(
                            group_id=grp.id,
                            fk_screen_permission=sp,
                            is_related=True,
                        )
                    )

        GroupScreenPermission.objects.bulk_create(gsp_rows)

    # ── 8. التأكد من توافق fk_user_type_id لكل مستخدم مع مجموعته ──
    User.objects.filter(username__in=['coordinator', 'admin', 'uni_admin', 'chair', 'data_entry']).update(fk_user_type_id=3)
    User.objects.filter(username__in=['supervisor', 'supervisor_salem']).update(fk_user_type_id=5)
    User.objects.filter(username__startswith='student_').update(fk_user_type_id=2)


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('gpms', '0013_fix_user_management_screen_json_fields'),
    ]

    operations = [
        migrations.RunPython(align_role_groups_and_usertype_screens, noop_reverse),
    ]

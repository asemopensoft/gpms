"""
gpms/migrations/0005_seed_gpms_groups.py
بذر مجموعات مستخدمي GPMS مع ربطها بشاشات الكور تماماً كما في UMS والبوابة.

المجموعات:
  G1: مديرو GPMS (admin)        — كل الشاشات بكل الصلاحيات
  G2: مدخلو البيانات            — المشاريع + التصنيفات (عرض+إضافة+تعديل)
  G3: مديرو الجامعات            — الفرق + الطلب + المشاريع (عرض+تعديل)
  G4: رؤساء الأقسام             — المقترحات + الفرق + التقييم (عرض+تعديل)
  G5: المشرفون الأكاديميون      — المقترحات + الفرق (عرض فقط + مراجعة)
  G6: الطلاب                    — المشاريع+الفرق+المقترحات (عرض+إضافة محدودة)
  G7: القراءة فقط               — جميع الشاشات (عرض فقط)
"""
from django.db import migrations


# ─── Operation type IDs (من CorePermission) ───
VIEW   = 1
ADD    = 2
EDIT   = 3
DETAIL = 4
EXPORT = 6
SELECT = 10

ALL_OPS    = [VIEW, ADD, EDIT, DETAIL, EXPORT, SELECT]
VIEW_ONLY  = [VIEW, DETAIL, SELECT]
VIEW_EDIT  = [VIEW, ADD, EDIT, DETAIL, EXPORT, SELECT]
VIEW_ADD   = [VIEW, ADD, DETAIL, SELECT]

# ─── ScreenPermission IDs من migration 0004 ───
# مفتاح: ViewSet name → {operation_type: screen_permission_id}
SP_MAP = {
    'SuggestedProjectMVS':          {1:385, 2:386, 3:387, 4:388, 6:389, 10:390},
    'ExecutedProjectMVS':           {1:391, 2:392, 3:393, 4:394, 6:395, 10:396},
    'ProjectTeamMVS':               {1:397, 2:398, 3:399, 4:400, 6:401, 10:402},
    'TeamMemberMVS':                {1:403, 2:404, 3:405, 4:406, 6:407, 10:408},
    'TeamJoinRequestMVS':           {1:409, 2:410, 3:411, 4:412, 6:413, 10:414},
    'TeamWithdrawalRequestMVS':     {1:415, 2:416, 3:417, 4:418, 6:419, 10:420},
    'TeamDecisionLogMVS':           {1:421, 4:422, 10:423},
    'StudentSuggestionMVS':         {1:424, 2:425, 3:426, 4:427, 6:428, 10:429},
    'StudentProposalMVS':           {1:430, 2:431, 3:432, 4:433, 6:434, 10:435},
    'ProposalVersionMVS':           {1:436, 4:437, 10:438},
    'ProposalReviewMVS':            {1:439, 2:440, 3:441, 4:442, 6:443, 10:444},
    'JourneyStepMVS':               {1:445, 2:446, 3:447, 4:448, 6:449, 10:450},
    'CriteriaSetMVS':               {1:451, 2:452, 3:453, 4:454, 6:455, 10:456},
    'SelectionCriterionMVS':        {1:457, 2:458, 3:459, 4:460, 6:461, 10:462},
    'RoadmapTemplateMVS':           {1:463, 2:464, 3:465, 4:466, 6:467, 10:468},
    'MasterRoadmapPhaseMVS':        {1:469, 2:470, 3:471, 4:472, 6:473, 10:474},
    'YearlyRoadmapMVS':             {1:475, 2:476, 3:477, 4:478, 6:479, 10:480},
    'YearlyRoadmapPhaseMVS':        {1:481, 2:482, 3:483, 4:484, 6:485, 10:486},
    'TeamProgressUpdateMVS':        {1:487, 2:488, 3:489, 4:490, 6:491, 10:492},
    'SharedServiceMVS':             {1:493, 2:494, 3:495, 4:496, 6:497, 10:498},
    'OutputTypeMVS':                {1:499, 2:500, 3:501, 4:502, 6:503, 10:504},
    'ProjectTrackMVS':              {1:505, 2:506, 3:507, 4:508, 6:509, 10:510},
    'ProjectTrackSpecializationMVS':{1:511, 2:512, 3:513, 4:514, 6:515, 10:516},
    'DifficultyLevelMVS':           {1:517, 2:518, 3:519, 4:520, 6:521, 10:522},
    'TargetSectorMVS':              {1:523, 2:524, 3:525, 4:526, 6:527, 10:528},
    'TagMVS':                       {1:529, 2:530, 3:531, 4:532, 6:533, 10:534},
    'FAQCategoryMVS':               {1:535, 2:536, 3:537, 4:538, 6:539, 10:540},
    'FAQMVS':                       {1:541, 2:542, 3:543, 4:544, 6:545, 10:546},
    'ContentPageMVS':               {1:547, 2:548, 3:549, 4:550, 6:551, 10:552},
    'AnnouncementMVS':              {1:553, 2:554, 3:555, 4:556, 6:557, 10:558},
    'SystemSettingMVS':             {1:559, 2:560, 3:561, 4:562, 6:563, 10:564},
    'ContactInquiryMVS':            {1:565, 2:566, 3:567, 4:568, 6:569, 10:570},
    'AuditLogMVS':                  {1:571, 4:572, 10:573},
    'EcosystemNodeMVS':             {1:574, 2:575, 3:576, 4:577, 6:578, 10:579},
    'UserRoleAssignmentMVS':        {1:580, 2:581, 3:582, 4:583, 6:584, 10:585},
}

ALL_VIEWS = list(SP_MAP.keys())

# ─── تعريف صلاحيات كل مجموعة ───
# {view_name: [operation_types]}
GROUP_PERMISSIONS = {
    # G1: مديرو GPMS — كل شيء
    'GPMS_ADMIN': {v: ALL_OPS for v in ALL_VIEWS},

    # G2: مدخلو البيانات — المشاريع والتصنيفات (write) + قراءة الباقي
    'GPMS_DATA_ENTRY': {
        'SuggestedProjectMVS':          VIEW_EDIT,
        'ExecutedProjectMVS':           VIEW_ONLY,
        'ProjectTeamMVS':               VIEW_ONLY,
        'TeamMemberMVS':                VIEW_ONLY,
        'TeamJoinRequestMVS':           VIEW_ONLY,
        'TeamWithdrawalRequestMVS':     VIEW_ONLY,
        'TeamDecisionLogMVS':           [VIEW, DETAIL, SELECT],
        'StudentSuggestionMVS':         VIEW_ONLY,
        'StudentProposalMVS':           VIEW_ONLY,
        'ProposalVersionMVS':           [VIEW, DETAIL, SELECT],
        'ProposalReviewMVS':            VIEW_ONLY,
        'JourneyStepMVS':               VIEW_EDIT,
        'CriteriaSetMVS':               VIEW_EDIT,
        'SelectionCriterionMVS':        VIEW_EDIT,
        'RoadmapTemplateMVS':           VIEW_EDIT,
        'MasterRoadmapPhaseMVS':        VIEW_EDIT,
        'YearlyRoadmapMVS':             VIEW_EDIT,
        'YearlyRoadmapPhaseMVS':        VIEW_EDIT,
        'TeamProgressUpdateMVS':        VIEW_ONLY,
        'SharedServiceMVS':             VIEW_EDIT,
        'OutputTypeMVS':                VIEW_EDIT,
        'ProjectTrackMVS':              VIEW_EDIT,
        'ProjectTrackSpecializationMVS':VIEW_EDIT,
        'DifficultyLevelMVS':           VIEW_EDIT,
        'TargetSectorMVS':              VIEW_EDIT,
        'TagMVS':                       VIEW_EDIT,
        'FAQCategoryMVS':               VIEW_EDIT,
        'FAQMVS':                       VIEW_EDIT,
        'ContentPageMVS':               VIEW_EDIT,
        'AnnouncementMVS':              VIEW_EDIT,
        'SystemSettingMVS':             VIEW_ONLY,
        'ContactInquiryMVS':            VIEW_ONLY,
        'AuditLogMVS':                  [VIEW, DETAIL, SELECT],
        'EcosystemNodeMVS':             VIEW_EDIT,
        'UserRoleAssignmentMVS':        VIEW_ONLY,
    },

    # G3: مديرو الجامعات — الفرق والمشاريع والمقترحات
    'GPMS_UNIVERSITY_ADMIN': {
        'SuggestedProjectMVS':          [VIEW, ADD, EDIT, DETAIL, SELECT],
        'ExecutedProjectMVS':           VIEW_ONLY,
        'ProjectTeamMVS':               VIEW_EDIT,
        'TeamMemberMVS':                VIEW_EDIT,
        'TeamJoinRequestMVS':           VIEW_EDIT,
        'TeamWithdrawalRequestMVS':     VIEW_EDIT,
        'TeamDecisionLogMVS':           [VIEW, DETAIL, SELECT],
        'StudentSuggestionMVS':         VIEW_ONLY,
        'StudentProposalMVS':           VIEW_ONLY,
        'ProposalVersionMVS':           [VIEW, DETAIL, SELECT],
        'ProposalReviewMVS':            VIEW_ONLY,
        'JourneyStepMVS':               VIEW_ONLY,
        'CriteriaSetMVS':               VIEW_ONLY,
        'SelectionCriterionMVS':        VIEW_ONLY,
        'RoadmapTemplateMVS':           VIEW_ONLY,
        'MasterRoadmapPhaseMVS':        VIEW_ONLY,
        'YearlyRoadmapMVS':             VIEW_ONLY,
        'YearlyRoadmapPhaseMVS':        VIEW_ONLY,
        'TeamProgressUpdateMVS':        VIEW_ONLY,
        'SharedServiceMVS':             VIEW_ONLY,
        'OutputTypeMVS':                VIEW_ONLY,
        'ProjectTrackMVS':              VIEW_ONLY,
        'ProjectTrackSpecializationMVS':VIEW_ONLY,
        'DifficultyLevelMVS':           VIEW_ONLY,
        'TargetSectorMVS':              VIEW_ONLY,
        'TagMVS':                       VIEW_ONLY,
        'FAQCategoryMVS':               VIEW_ONLY,
        'FAQMVS':                       VIEW_ONLY,
        'ContentPageMVS':               VIEW_ONLY,
        'AnnouncementMVS':              VIEW_ONLY,
        'SystemSettingMVS':             VIEW_ONLY,
        'ContactInquiryMVS':            VIEW_ONLY,
        'AuditLogMVS':                  [VIEW, DETAIL, SELECT],
        'EcosystemNodeMVS':             VIEW_ONLY,
        'UserRoleAssignmentMVS':        VIEW_EDIT,
    },

    # G4: رؤساء الأقسام — اعتماد الفرق والبروبوزلات
    'GPMS_DEPT_HEAD': {
        'SuggestedProjectMVS':          VIEW_ONLY,
        'ExecutedProjectMVS':           VIEW_ONLY,
        'ProjectTeamMVS':               VIEW_EDIT,
        'TeamMemberMVS':                VIEW_ONLY,
        'TeamJoinRequestMVS':           VIEW_EDIT,
        'TeamWithdrawalRequestMVS':     VIEW_EDIT,
        'TeamDecisionLogMVS':           [VIEW, DETAIL, SELECT],
        'StudentSuggestionMVS':         VIEW_EDIT,
        'StudentProposalMVS':           VIEW_EDIT,
        'ProposalVersionMVS':           [VIEW, DETAIL, SELECT],
        'ProposalReviewMVS':            VIEW_EDIT,
        'JourneyStepMVS':               VIEW_ONLY,
        'CriteriaSetMVS':               VIEW_ONLY,
        'SelectionCriterionMVS':        VIEW_ONLY,
        'RoadmapTemplateMVS':           VIEW_ONLY,
        'MasterRoadmapPhaseMVS':        VIEW_ONLY,
        'YearlyRoadmapMVS':             VIEW_EDIT,
        'YearlyRoadmapPhaseMVS':        VIEW_EDIT,
        'TeamProgressUpdateMVS':        VIEW_ONLY,
        'SharedServiceMVS':             VIEW_ONLY,
        'OutputTypeMVS':                VIEW_ONLY,
        'ProjectTrackMVS':              VIEW_ONLY,
        'ProjectTrackSpecializationMVS':VIEW_ONLY,
        'DifficultyLevelMVS':           VIEW_ONLY,
        'TargetSectorMVS':              VIEW_ONLY,
        'TagMVS':                       VIEW_ONLY,
        'FAQCategoryMVS':               VIEW_ONLY,
        'FAQMVS':                       VIEW_ONLY,
        'ContentPageMVS':               VIEW_ONLY,
        'AnnouncementMVS':              VIEW_ONLY,
        'SystemSettingMVS':             VIEW_ONLY,
        'ContactInquiryMVS':            VIEW_ONLY,
        'AuditLogMVS':                  [VIEW, DETAIL, SELECT],
        'EcosystemNodeMVS':             VIEW_ONLY,
        'UserRoleAssignmentMVS':        VIEW_ONLY,
    },

    # G5: المشرفون الأكاديميون — مراجعة البروبوزلات
    'GPMS_SUPERVISOR': {
        'SuggestedProjectMVS':          VIEW_ONLY,
        'ExecutedProjectMVS':           VIEW_ONLY,
        'ProjectTeamMVS':               VIEW_ONLY,
        'TeamMemberMVS':                VIEW_ONLY,
        'TeamJoinRequestMVS':           VIEW_ONLY,
        'TeamWithdrawalRequestMVS':     VIEW_ONLY,
        'TeamDecisionLogMVS':           [VIEW, DETAIL, SELECT],
        'StudentSuggestionMVS':         VIEW_ONLY,
        'StudentProposalMVS':           VIEW_EDIT,
        'ProposalVersionMVS':           [VIEW, DETAIL, SELECT],
        'ProposalReviewMVS':            [VIEW, ADD, DETAIL, SELECT],
        'JourneyStepMVS':               VIEW_ONLY,
        'CriteriaSetMVS':               VIEW_ONLY,
        'SelectionCriterionMVS':        VIEW_ONLY,
        'RoadmapTemplateMVS':           VIEW_ONLY,
        'MasterRoadmapPhaseMVS':        VIEW_ONLY,
        'YearlyRoadmapMVS':             VIEW_ONLY,
        'YearlyRoadmapPhaseMVS':        VIEW_ONLY,
        'TeamProgressUpdateMVS':        [VIEW, ADD, DETAIL, SELECT],
        'SharedServiceMVS':             VIEW_ONLY,
        'OutputTypeMVS':                VIEW_ONLY,
        'ProjectTrackMVS':              VIEW_ONLY,
        'ProjectTrackSpecializationMVS':VIEW_ONLY,
        'DifficultyLevelMVS':           VIEW_ONLY,
        'TargetSectorMVS':              VIEW_ONLY,
        'TagMVS':                       VIEW_ONLY,
        'FAQCategoryMVS':               VIEW_ONLY,
        'FAQMVS':                       VIEW_ONLY,
        'ContentPageMVS':               VIEW_ONLY,
        'AnnouncementMVS':              VIEW_ONLY,
        'SystemSettingMVS':             VIEW_ONLY,
        'ContactInquiryMVS':            VIEW_ONLY,
        'AuditLogMVS':                  [VIEW, DETAIL, SELECT],
        'EcosystemNodeMVS':             VIEW_ONLY,
        'UserRoleAssignmentMVS':        VIEW_ONLY,
    },

    # G6: الطلاب — إنشاء فرق وبروبوزلات
    'GPMS_STUDENT': {
        'SuggestedProjectMVS':          VIEW_ONLY,
        'ExecutedProjectMVS':           VIEW_ONLY,
        'ProjectTeamMVS':               [VIEW, ADD, DETAIL, SELECT],
        'TeamMemberMVS':                VIEW_ONLY,
        'TeamJoinRequestMVS':           [VIEW, ADD, DETAIL, SELECT],
        'TeamWithdrawalRequestMVS':     [VIEW, ADD, DETAIL, SELECT],
        'TeamDecisionLogMVS':           [VIEW, DETAIL, SELECT],
        'StudentSuggestionMVS':         [VIEW, ADD, DETAIL, SELECT],
        'StudentProposalMVS':           [VIEW, ADD, DETAIL, SELECT],
        'ProposalVersionMVS':           [VIEW, DETAIL, SELECT],
        'ProposalReviewMVS':            VIEW_ONLY,
        'JourneyStepMVS':               VIEW_ONLY,
        'CriteriaSetMVS':               VIEW_ONLY,
        'SelectionCriterionMVS':        VIEW_ONLY,
        'RoadmapTemplateMVS':           VIEW_ONLY,
        'MasterRoadmapPhaseMVS':        VIEW_ONLY,
        'YearlyRoadmapMVS':             VIEW_ONLY,
        'YearlyRoadmapPhaseMVS':        VIEW_ONLY,
        'TeamProgressUpdateMVS':        VIEW_ONLY,
        'SharedServiceMVS':             VIEW_ONLY,
        'OutputTypeMVS':                VIEW_ONLY,
        'ProjectTrackMVS':              VIEW_ONLY,
        'ProjectTrackSpecializationMVS':VIEW_ONLY,
        'DifficultyLevelMVS':           VIEW_ONLY,
        'TargetSectorMVS':              VIEW_ONLY,
        'TagMVS':                       VIEW_ONLY,
        'FAQCategoryMVS':               VIEW_ONLY,
        'FAQMVS':                       VIEW_ONLY,
        'ContentPageMVS':               VIEW_ONLY,
        'AnnouncementMVS':              VIEW_ONLY,
        'SystemSettingMVS':             [VIEW, DETAIL, SELECT],
        'ContactInquiryMVS':            [VIEW, ADD, DETAIL, SELECT],
        'AuditLogMVS':                  [VIEW, DETAIL, SELECT],
        'EcosystemNodeMVS':             VIEW_ONLY,
        'UserRoleAssignmentMVS':        [VIEW, DETAIL, SELECT],
    },

    # G7: القراءة فقط — مراقبون وزوار مصادق عليهم
    'GPMS_READONLY': {v: VIEW_ONLY for v in ALL_VIEWS},
}

# تعريف بيانات المجموعات
GROUPS_DEF = [
    {
        'key':              'GPMS_ADMIN',
        'name_ar':          'مجموعة مديري GPMS',
        'name_en':          'GPMS Administrators',
        'is_active':        True,
        'for_manager':      True,
        'company_level':    50,
        'fk_organization_id': 2,
    },
    {
        'key':              'GPMS_DATA_ENTRY',
        'name_ar':          'مجموعة مدخلي البيانات',
        'name_en':          'GPMS Data Entry',
        'is_active':        True,
        'for_manager':      False,
        'company_level':    60,
        'fk_organization_id': 2,
    },
    {
        'key':              'GPMS_UNIVERSITY_ADMIN',
        'name_ar':          'مجموعة مديري الجامعات',
        'name_en':          'GPMS University Admins',
        'is_active':        True,
        'for_manager':      True,
        'company_level':    60,
        'fk_organization_id': 2,
    },
    {
        'key':              'GPMS_DEPT_HEAD',
        'name_ar':          'مجموعة رؤساء الأقسام',
        'name_en':          'GPMS Department Heads',
        'is_active':        True,
        'for_manager':      False,
        'company_level':    60,
        'fk_organization_id': 2,
    },
    {
        'key':              'GPMS_SUPERVISOR',
        'name_ar':          'مجموعة المشرفين الأكاديميين',
        'name_en':          'GPMS Supervisors',
        'is_active':        True,
        'for_manager':      False,
        'company_level':    60,
        'fk_organization_id': 2,
    },
    {
        'key':              'GPMS_STUDENT',
        'name_ar':          'مجموعة الطلاب',
        'name_en':          'GPMS Students',
        'is_active':        True,
        'for_manager':      False,
        'company_level':    60,
        'fk_organization_id': 2,
    },
    {
        'key':              'GPMS_READONLY',
        'name_ar':          'مجموعة المراقبين (قراءة فقط)',
        'name_en':          'GPMS Read Only',
        'is_active':        True,
        'for_manager':      False,
        'company_level':    60,
        'fk_organization_id': 2,
    },
]


def seed_groups(apps, schema_editor):
    CustomGroup = apps.get_model('usermanager', 'CustomGroup')
    Organization = apps.get_model('common', 'Organization')
    GroupScreenPermission = apps.get_model('screens', 'GroupScreenPermission')
    ScreenPermission = apps.get_model('screens', 'ScreenPermission')

    # حل معرف المؤسسة ديناميكياً حتى تعمل الهجرة على قاعدة اختبار فارغة دون أخطاء FK
    default_org = Organization.objects.filter(id=2).first() or Organization.objects.first()
    if default_org is None:
        default_org = Organization.objects.create(
            name_ar='المؤسسة الافتراضية',
            name_en='Default Organization',
            company_level=60,
            type_of_main_system='access-login-role-university-management-system',
            branch_no='ORG-01',
        )
    default_org_id = default_org.id

    created_groups = {}

    for gdef_orig in GROUPS_DEF:
        gdef = dict(gdef_orig)
        key = gdef.pop('key')
        gdef['fk_organization_id'] = default_org_id
        name_en = gdef['name_en']
        group, created = CustomGroup.objects.get_or_create(
            name_en=name_en,
            defaults=gdef,
        )
        if not created:
            # تحديث البيانات إن كانت موجودة
            for field, val in gdef.items():
                setattr(group, field, val)
            group.save()
        created_groups[key] = group
        print(f"  {'Created' if created else 'Updated'} group: {gdef['name_ar']}")

    # بناء خريطة ScreenPermission ديناميكياً عبر (fk_screen__view, operation_type) بدلاً من PKs ثابتة
    sp_lookup = {
        (sp.fk_screen.view, sp.operation_type): sp
        for sp in ScreenPermission.objects.select_related('fk_screen').filter(
            fk_screen__view__in=ALL_VIEWS
        )
    }

    # ربط كل مجموعة بالشاشات المناسبة
    for key, screen_ops in GROUP_PERMISSIONS.items():
        group = created_groups[key]
        for view_name, ops in screen_ops.items():
            for op in ops:
                sp = sp_lookup.get((view_name, op))
                if sp is None:
                    continue
                GroupScreenPermission.objects.get_or_create(
                    group_id=group.id,
                    fk_screen_permission=sp,
                    defaults={'is_related': False},
                )

    print(f"  GroupScreenPermissions seeded for {len(GROUPS_DEF)} groups.")


def remove_gpms_groups(apps, schema_editor):
    CustomGroup = apps.get_model('usermanager', 'CustomGroup')
    group_names = [g['name_en'] for g in GROUPS_DEF]
    deleted_count, _ = CustomGroup.objects.filter(name_en__in=group_names).delete()
    print(f"  Removed {deleted_count} GPMS groups.")


class Migration(migrations.Migration):

    dependencies = [
        ('gpms', '0004_seed_gpms_screens'),
    ]

    operations = [
        migrations.RunPython(seed_groups, remove_gpms_groups),
    ]

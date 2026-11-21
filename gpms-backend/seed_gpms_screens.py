import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from OpenSoftCoreV41.screens.models.system import System, CompanySystem
from OpenSoftCoreV41.screens.models.screen import Screen, UserTypeScreens, ScreenPermission, GroupScreenPermission
from OpenSoftCoreV41.usermanager.models.User import User, CustomUserGroup
from OpenSoftCoreV41.usermanager.models.Group import CustomGroup
from OpenSoftCoreV41.common.models.Branch import Organization

print("Starting GPMS Screens Seeding (v9 Refactored Architecture)...")

# 1. System
system, created = System.objects.using('screen').get_or_create(
    id=1,
    defaults={
        'name_ar': 'نظام إدارة المشاريع البحثية والتخرج',
        'name_en': 'GPMS System',
        'description': 'منظومة إدارة مشاريع التخرج والبحث العلمي',
        'is_main': True,
        'icon': 'mdi-school',
        'for_admin': True,
        'for_ministry': True,
        'for_governorate': True,
        'for_directorate': True,
        'for_region': True,
        'for_company': True,
        'for_college': True,
        'order': 1,
    }
)
print(f"System: {system.name_ar} (id={system.id})")

for org_id in [1, 2]:
    CompanySystem.objects.using('screen').get_or_create(
        company_id=org_id,
        fk_system_id=system.id,
        defaults={'order': 1}
    )

# 2. Screens definitions
# screen_type: 1 = sidebar link, 3 = sidebar folder header without link
# Workflow screens map to custom Vue components; Lookup/Reference screens use InitializationView (component=None)
SCREENS_STRUCTURE = [
    # Dashboard
    {
        "name_ar": "لوحة متابعة المشاريع",
        "name_en": "Projects Dashboard",
        "route": "gpms-dashboard",
        "path": "gpms/dashboard",
        "component": "DashBoard",
        "back_end_link": "gpms/dashboard/",
        "icon": "mdi-view-dashboard-outline",
        "screen_type": 1,
        "type_of_screen": 3,
        "parent": None,
    },
    # Student & Public Portal Hub (P01-P09)
    {
        "name_ar": "بوابة الطالب والأهلية الأكاديمية",
        "name_en": "Student Portal & Eligibility Hub",
        "route": "gpms-student-portal",
        "path": "gpms/student-portal",
        "component": "StudentPortalHubView",
        "back_end_link": "gpms/suggested-project/",
        "icon": "mdi-compass-outline",
        "screen_type": 1,
        "type_of_screen": 3,
        "parent": None,
    },
    # Parent: إدارة المشاريع
    {
        "name_ar": "إدارة المشاريع",
        "name_en": "Projects Management",
        "route": "gpms-projects-group",
        "path": "gpms/projects-group",
        "component": None,
        "back_end_link": None,
        "icon": "mdi-folder-outline",
        "screen_type": 3,
        "type_of_screen": 3,
        "parent": None,
        "children": [
            {
                "name_ar": "المشاريع المقترحة",
                "name_en": "Suggested Projects",
                "route": "gpms-suggested-projects",
                "path": "gpms/suggested-projects",
                "component": "SuggestedProjectsView",
                "back_end_link": "gpms/suggested-project/",
                "icon": "mdi-folder-text-outline",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "المشاريع المنفذة والأرشيف",
                "name_en": "Executed Projects Archive",
                "route": "gpms-executed-projects",
                "path": "gpms/executed-projects",
                "component": "ExecutedProjectsView",
                "back_end_link": "gpms/executed-project/",
                "icon": "mdi-archive-check-outline",
                "screen_type": 1,
                "type_of_screen": 3,
            },
        ]
    },
    # Parent: إدارة الفرق والطلاب
    {
        "name_ar": "إدارة الفرق والطلاب",
        "name_en": "Teams & Students",
        "route": "gpms-teams-group",
        "path": "gpms/teams-group",
        "component": None,
        "back_end_link": None,
        "icon": "mdi-account-group-outline",
        "screen_type": 3,
        "type_of_screen": 3,
        "parent": None,
        "children": [
            {
                "name_ar": "فرق المشاريع",
                "name_en": "Project Teams",
                "route": "gpms-teams",
                "path": "gpms/teams",
                "component": "TeamsManagementView",
                "back_end_link": "gpms/team/",
                "icon": "mdi-account-group",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "أعضاء الفرق",
                "name_en": "Team Members",
                "route": "gpms-team-members",
                "path": "gpms/team-members",
                "component": None,
                "back_end_link": "gpms/team-member/",
                "icon": "mdi-account-multiple-check-outline",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "طلبات الانضمام للفرق",
                "name_en": "Join Requests",
                "route": "gpms-join-requests",
                "path": "gpms/join-requests",
                "component": "TeamJoinRequestsView",
                "back_end_link": "gpms/join-request/",
                "icon": "mdi-account-plus-outline",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "طلبات الانسحاب",
                "name_en": "Withdrawal Requests",
                "route": "gpms-withdrawal-requests",
                "path": "gpms/withdrawal-requests",
                "component": "TeamWithdrawalRequestsView",
                "back_end_link": "gpms/withdrawal-request/",
                "icon": "mdi-account-minus-outline",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "سجل قرارات الفرق",
                "name_en": "Team Decisions Log",
                "route": "gpms-team-decisions",
                "path": "gpms/team-decisions",
                "component": None,
                "back_end_link": "gpms/team-decision-log/",
                "icon": "mdi-clipboard-list-outline",
                "screen_type": 1,
                "type_of_screen": 3,
            },
        ]
    },
    # Parent: المقترحات والبروبوزلات
    {
        "name_ar": "المقترحات والبروبوزل",
        "name_en": "Proposals & Ideas",
        "route": "gpms-proposals-group",
        "path": "gpms/proposals-group",
        "component": None,
        "back_end_link": None,
        "icon": "mdi-file-document-edit-outline",
        "screen_type": 3,
        "type_of_screen": 3,
        "parent": None,
        "children": [
            {
                "name_ar": "مقترحات أفكار الطلاب",
                "name_en": "Student Project Ideas",
                "route": "gpms-student-suggestions",
                "path": "gpms/student-suggestions",
                "component": "StudentIdeasWorkspaceView",
                "back_end_link": "gpms/student-suggestion/",
                "icon": "mdi-lightbulb-on-outline",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "مقترحات المشاريع (البروبوزل)",
                "name_en": "Project Proposals",
                "route": "gpms-proposals",
                "path": "gpms/proposals",
                "component": "ProposalReviewWorkflowView",
                "back_end_link": "gpms/proposal/",
                "icon": "mdi-file-document-check-outline",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "نسخ ومراجعات البروبوزل",
                "name_en": "Proposal Review Versions",
                "route": "gpms-proposal-versions",
                "path": "gpms/proposal-versions",
                "component": "ProposalVersionsHistoryView",
                "back_end_link": "gpms/proposal-version/",
                "icon": "mdi-history",
                "screen_type": 1,
                "type_of_screen": 3,
            },
        ]
    },
    # Parent: الإرشاد والتقييم الأكاديمي
    {
        "name_ar": "الإرشاد والتقييم الأكاديمي",
        "name_en": "Academic Guide & Evaluation",
        "route": "gpms-guide-group",
        "path": "gpms/guide-group",
        "component": None,
        "back_end_link": None,
        "icon": "mdi-school-outline",
        "screen_type": 3,
        "type_of_screen": 3,
        "parent": None,
        "children": [
            {
                "name_ar": "رحلة الطالب الأكاديمية",
                "name_en": "Student Journey Steps",
                "route": "gpms-journey-steps",
                "path": "gpms/journey-steps",
                "component": "AcademicJourneyStepperView",
                "back_end_link": "gpms/journey-step/",
                "icon": "mdi-map-marker-path",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "مجموعات معايير التقييم",
                "name_en": "Evaluation Criteria Sets",
                "route": "gpms-criteria-sets",
                "path": "gpms/criteria-sets",
                "component": "EvaluationCriteriaSetsView",
                "back_end_link": "gpms/criteria-set/",
                "icon": "mdi-format-list-checks",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "معايير الاختيار والمفاضلة",
                "name_en": "Selection Criteria",
                "route": "gpms-selection-criteria",
                "path": "gpms/selection-criteria",
                "component": "SelectionCriteriaRubricView",
                "back_end_link": "gpms/selection-criterion/",
                "icon": "mdi-scale-balance",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "قوالب خارطة التطور",
                "name_en": "Roadmap Templates",
                "route": "gpms-roadmap-templates",
                "path": "gpms/roadmap-templates",
                "component": None,
                "back_end_link": "gpms/roadmap-template/",
                "icon": "mdi-timeline-outline",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "الخارطة السنوية للجامعة",
                "name_en": "Yearly Roadmaps",
                "route": "gpms-yearly-roadmaps",
                "path": "gpms/yearly-roadmaps",
                "component": "YearlyRoadmapGanttView",
                "back_end_link": "gpms/yearly-roadmap/",
                "icon": "mdi-calendar-range",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "الخدمات والموارد المشتركة",
                "name_en": "Shared Services",
                "route": "gpms-shared-services",
                "path": "gpms/shared-services",
                "component": None,
                "back_end_link": "gpms/shared-service/",
                "icon": "mdi-share-variant-outline",
                "screen_type": 1,
                "type_of_screen": 3,
            },
        ]
    },
    # Parent: التصنيفات الديناميكية (Lookup Tables -> InitializationView)
    {
        "name_ar": "التصنيفات الديناميكية",
        "name_en": "Dynamic Classifications",
        "route": "gpms-classifications-group",
        "path": "gpms/classifications-group",
        "component": None,
        "back_end_link": None,
        "icon": "mdi-tag-multiple-outline",
        "screen_type": 3,
        "type_of_screen": 3,
        "parent": None,
        "children": [
            {
                "name_ar": "أنواع المخرجات",
                "name_en": "Output Types",
                "route": "gpms-output-types",
                "path": "gpms/output-types",
                "component": None,
                "back_end_link": "gpms/output-type/",
                "icon": "mdi-shape-outline",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "مسارات المشاريع",
                "name_en": "Project Tracks",
                "route": "gpms-project-tracks",
                "path": "gpms/project-tracks",
                "component": None,
                "back_end_link": "gpms/project-track/",
                "icon": "mdi-transit-connection-variant",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "مستويات الصعوبة",
                "name_en": "Difficulty Levels",
                "route": "gpms-difficulty-levels",
                "path": "gpms/difficulty-levels",
                "component": None,
                "back_end_link": "gpms/difficulty-level/",
                "icon": "mdi-speedometer",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "القطاعات المستهدفة",
                "name_en": "Target Sectors",
                "route": "gpms-target-sectors",
                "path": "gpms/target-sectors",
                "component": None,
                "back_end_link": "gpms/target-sector/",
                "icon": "mdi-domain",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "الوسوم والكلمات المفتاحية",
                "name_en": "Tags",
                "route": "gpms-tags",
                "path": "gpms/tags",
                "component": None,
                "back_end_link": "gpms/tag/",
                "icon": "mdi-tag-outline",
                "screen_type": 1,
                "type_of_screen": 3,
            },
        ]
    },
    # Parent: إعدادات المنظومة والتدقيق
    {
        "name_ar": "إعدادات المنظومة والتدقيق",
        "name_en": "System Settings & Audit",
        "route": "gpms-settings-group",
        "path": "gpms/settings-group",
        "component": None,
        "back_end_link": None,
        "icon": "mdi-cog-outline",
        "screen_type": 3,
        "type_of_screen": 3,
        "parent": None,
        "children": [
            {
                "name_ar": "الأسئلة الشائعة",
                "name_en": "FAQs",
                "route": "gpms-faqs",
                "path": "gpms/faqs",
                "component": "FAQAccordionView",
                "back_end_link": "gpms/faq/",
                "icon": "mdi-frequently-asked-questions",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "إعدادات GPMS العامة",
                "name_en": "GPMS General Settings",
                "route": "gpms-system-settings",
                "path": "gpms/system-settings",
                "component": None,
                "back_end_link": "gpms/system-setting/",
                "icon": "mdi-tune-vertical",
                "screen_type": 1,
                "type_of_screen": 3,
            },
            {
                "name_ar": "سجل التدقيق والأمان",
                "name_en": "Audit & Security Logs",
                "route": "gpms-audit-logs",
                "path": "gpms/audit-logs",
                "component": "AuditLogStreamView",
                "back_end_link": "gpms/audit-log/",
                "icon": "mdi-shield-check-outline",
                "screen_type": 1,
                "type_of_screen": 3,
            },
        ]
    },
]

order = 1
SCREEN_MODELS_MAP = {
    "gpms-suggested-projects": {"main_model": "SuggestedProject", "fields": ["number", "title", "fk_output_type", "fk_track", "fk_difficulty", "fk_sector", "description", "problem", "example", "student_benefits", "community_impact", "suggested_tech", "min_team_size", "max_team_size"]},
    "gpms-executed-projects": {"main_model": "ExecutedProject", "fields": ["title", "fk_branch", "methodologies", "status", "outcome_summary", "recommendations", "final_score"]},
    "gpms-teams": {"main_model": "ProjectTeam", "fields": ["fk_project", "fk_branch", "min_size_at_creation", "capacity_snapshot", "status", "decision_reason"]},
    "gpms-team-members": {"main_model": "TeamMember", "fields": ["fk_team", "fk_student_id", "status", "is_representative"]},
    "gpms-join-requests": {"main_model": "TeamJoinRequest", "fields": ["fk_team", "fk_student_id", "reason", "status", "decision_reason"]},
    "gpms-withdrawal-requests": {"main_model": "TeamWithdrawalRequest", "fields": ["fk_team", "fk_member", "reason", "status", "decision_reason"]},
    "gpms-team-decisions": {"main_model": "TeamDecisionLog", "fields": ["fk_team", "decision", "reason", "is_override"]},
    "gpms-student-suggestions": {"main_model": "StudentSuggestion", "fields": ["title", "fk_output_type", "fk_track", "description", "problem", "proposed_solution", "suggested_tech", "status"]},
    "gpms-proposals": {"main_model": "StudentProposal", "fields": ["fk_team", "title", "status", "current_version"]},
    "gpms-proposal-versions": {"main_model": "ProposalVersion", "fields": ["fk_proposal", "version_number", "problem_statement", "proposed_solution", "methodology", "technologies", "work_plan"]},
    "gpms-journey-steps": {"main_model": "JourneyStep", "fields": ["fk_output_type", "title_ar", "title_en", "icon", "short_description", "detailed_explanation", "tips", "examples", "resource_links", "duration", "order", "is_published"]},
    "gpms-criteria-sets": {"main_model": "CriteriaSet", "fields": ["name_ar", "fk_output_type", "version", "is_published"]},
    "gpms-selection-criteria": {"main_model": "SelectionCriterion", "fields": ["fk_set", "name_ar", "name_en", "description", "weight", "questions", "order"]},
    "gpms-roadmap-templates": {"main_model": "RoadmapTemplate", "fields": ["title_ar", "fk_output_type", "fk_track", "is_default"]},
    "gpms-yearly-roadmaps": {"main_model": "YearlyRoadmap", "fields": ["fk_template", "fk_branch", "is_customized"]},
    "gpms-shared-services": {"main_model": "SharedService", "fields": ["name_ar", "name_en", "description", "icon", "is_future", "order"]},
    "gpms-output-types": {"main_model": "OutputType", "fields": ["name_ar", "name_en", "code_prefix", "icon", "color", "description", "order"]},
    "gpms-project-tracks": {"main_model": "ProjectTrack", "fields": ["name_ar", "name_en", "icon", "color", "description", "skills", "career_paths", "why_important"]},
    "gpms-difficulty-levels": {"main_model": "DifficultyLevel", "fields": ["name_ar", "name_en", "color", "description", "order"]},
    "gpms-target-sectors": {"main_model": "TargetSector", "fields": ["name_ar", "name_en", "icon", "color", "description"]},
    "gpms-tags": {"main_model": "Tag", "fields": ["name", "color", "description", "is_active"]},
    "gpms-faqs": {"main_model": "FAQ", "fields": ["fk_category", "question_ar", "question_en", "answer_ar", "answer_en", "is_published", "order"]},
    "gpms-system-settings": {"main_model": "SystemSetting", "fields": ["key", "value", "description"]},
    "gpms-audit-logs": {"main_model": "AuditLog", "fields": ["action", "entity_type", "entity_id", "reason", "ip_address"]},
}

created_screens = []

def save_screen(item, parent_obj=None):
    global order
    children = item.pop("children", [])

    cfg = SCREEN_MODELS_MAP.get(item["route"])
    json_fields = {
        "main_model": cfg["main_model"],
        "fields": [{"name": fn} for fn in cfg["fields"]]
    } if cfg else None

    defaults_dict = {
        "name_ar": item["name_ar"],
        "name_en": item["name_en"],
        "path": item["path"],
        "component": item.get("component"),
        "back_end_link": item.get("back_end_link"),
        "icon": item.get("icon"),
        "screen_type": item.get("screen_type", 1),
        "type_of_screen": item.get("type_of_screen", 3),
        "fk_parent_screen": parent_obj,
        "fk_default_system": system,
        "order_in_default_system": order,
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
    if json_fields:
        defaults_dict["json_fields"] = json_fields

    screen_obj, _ = Screen.objects.using('screen').update_or_create(
        route=item["route"],
        defaults=defaults_dict
    )
    order += 1
    created_screens.append(screen_obj)
    print(f"  + Screen saved: {screen_obj.name_ar} (id={screen_obj.id}, route={screen_obj.route}, component={screen_obj.component})")

    for child in children:
        save_screen(child, parent_obj=screen_obj)

for item in SCREENS_STRUCTURE:
    save_screen(item)

print(f"\nTotal Screens Created/Updated: {len(created_screens)}")

# 3. UserTypeScreens - link screens to user types
user_type_ids = [2, 3, 5]
uts_created = 0
for sc in created_screens:
    for ut_id in user_type_ids:
        _, c = UserTypeScreens.objects.using('screen').get_or_create(
            fk_screen_id=sc.id,
            user_type_id=ut_id
        )
        if c:
            uts_created += 1

print(f"Total UserTypeScreens mappings created: {uts_created}")

# 4. Seed ScreenPermission, CustomGroup, and GroupScreenPermission so non-superusers get valid screen permissions in profile
default_org = Organization.objects.filter(company_level=2).first() or Organization.objects.first()
gpms_group, _ = CustomGroup.objects.get_or_create(
    name_ar="مجموعة مستخدمي منظومة GPMS",
    defaults={
        "name_en": "GPMS Users Group",
        "is_active": True,
        "for_manager": False,
        "company_level": getattr(default_org, "company_level", 2) if default_org else 2,
        "fk_organization": default_org,
    }
)

perm_ids = []
for sc in created_screens:
    for op_type in range(1, 13):
        sp, _ = ScreenPermission.objects.using('screen').get_or_create(
            fk_screen_id=sc.id,
            operation_type=op_type,
        )
        perm_ids.append(sp.id)
        GroupScreenPermission.objects.using('screen').get_or_create(
            group_id=gpms_group.id,
            fk_screen_permission_id=sp.id,
            defaults={"is_related": False},
        )

for u in User.objects.all():
    if default_org and not getattr(u, "fk_organization_id", None):
        u.fk_organization = default_org
        u.save(update_fields=["fk_organization"])
    CustomUserGroup.objects.get_or_create(fk_user=u, fk_group=gpms_group)

print(f"Total ScreenPermissions linked to GPMS Group (id={gpms_group.id}): {len(perm_ids)}")

# 5. Security enforcement: Ensure students and non-central staff NEVER have superuser/staff privileges!
User.objects.filter(username__startswith='student').update(
    is_superuser=False,
    is_staff=False,
    is_manager=False,
)
User.objects.filter(username__in=['supervisor', 'supervisor_salem', 'chair', 'data_entry', 'uni_admin']).update(
    is_superuser=False,
    is_staff=False,
    is_manager=False,
)
print("Verified strict role separation: students and non-central roles have is_superuser=False, is_staff=False.")
print("GPMS Screens Seeding Finished Successfully!")

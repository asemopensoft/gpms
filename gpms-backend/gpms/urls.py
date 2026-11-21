"""
gpms/urls.py
جميع مسارات GPMS
"""
from rest_framework.routers import DefaultRouter
from django.urls import path

router = DefaultRouter()

# ═══ التصنيفات الديناميكية ═══
from gpms.apis.classifications import (
    OutputTypeMVS, ProjectTrackMVS,
    DifficultyLevelMVS, TargetSectorMVS, TagMVS,
    ProjectTrackSpecializationMVS,
)
router.register(r'output-type', OutputTypeMVS)
router.register(r'project-track', ProjectTrackMVS)
router.register(r'difficulty-level', DifficultyLevelMVS)
router.register(r'target-sector', TargetSectorMVS)
router.register(r'tag', TagMVS)
router.register(r'track-specialization', ProjectTrackSpecializationMVS)  # P3

# ═══ المشاريع ═══
from gpms.apis.projects import SuggestedProjectMVS, ExecutedProjectMVS
router.register(r'suggested-project', SuggestedProjectMVS)
router.register(r'executed-project', ExecutedProjectMVS)

# ═══ الفرق وطلبات العضوية ═══
from gpms.apis.teams import (
    ProjectTeamMVS, TeamMemberMVS,
    TeamJoinRequestMVS, TeamWithdrawalRequestMVS, TeamDecisionLogMVS
)
router.register(r'team', ProjectTeamMVS)
router.register(r'team-member', TeamMemberMVS)
router.register(r'join-request', TeamJoinRequestMVS)
router.register(r'withdrawal-request', TeamWithdrawalRequestMVS)
router.register(r'team-decision-log', TeamDecisionLogMVS)

# ═══ الاقتراحات والبروبوزل ═══
from gpms.apis.proposals import (
    StudentSuggestionMVS, StudentProposalMVS, ProposalVersionMVS, ProposalReviewMVS
)
router.register(r'student-suggestion', StudentSuggestionMVS)
router.register(r'proposal', StudentProposalMVS)
router.register(r'proposal-version', ProposalVersionMVS)
router.register(r'proposal-review', ProposalReviewMVS)

# ═══ الإرشاد والتقييم ═══
from gpms.apis.evaluation import (
    JourneyStepMVS, CriteriaSetMVS, SelectionCriterionMVS
)
router.register(r'journey-step', JourneyStepMVS)
router.register(r'criteria-set', CriteriaSetMVS)
router.register(r'selection-criterion', SelectionCriterionMVS)

# ═══ الخارطة السنوية وتتبع تقدم الفرق ═══
from gpms.apis.roadmap import (
    RoadmapTemplateMVS, MasterRoadmapPhaseMVS,
    YearlyRoadmapMVS, YearlyRoadmapPhaseMVS,
    TeamProgressUpdateMVS, SharedServiceMVS
)
router.register(r'roadmap-template', RoadmapTemplateMVS)
router.register(r'roadmap-phase', MasterRoadmapPhaseMVS)
router.register(r'yearly-roadmap', YearlyRoadmapMVS)
router.register(r'yearly-roadmap-phase', YearlyRoadmapPhaseMVS)
router.register(r'team-progress-update', TeamProgressUpdateMVS)
router.register(r'shared-service', SharedServiceMVS)

# ═══ المحتوى والإعدادات ═══
from gpms.apis.content import (
    FAQCategoryMVS, FAQMVS, ContentPageMVS, AnnouncementMVS,
    SystemSettingMVS, ContactInquiryMVS, AuditLogMVS, EcosystemNodeMVS
)
router.register(r'faq-category', FAQCategoryMVS)
router.register(r'faq', FAQMVS)
router.register(r'content-page', ContentPageMVS)
router.register(r'announcement', AnnouncementMVS)
router.register(r'system-setting', SystemSettingMVS)
router.register(r'contact-inquiry', ContactInquiryMVS)
router.register(r'audit-log', AuditLogMVS)
router.register(r'ecosystem-node', EcosystemNodeMVS)

# ═══ Dashboard & UMS Lookups ═══
from gpms.apis.dashboard import GPMSDashboardAPIView, UMSLookupsAPIView

# ═══ P4: تعيينات الأدوار ═══
from gpms.apis.roles import UserRoleAssignmentMVS
router.register(r'user-role', UserRoleAssignmentMVS)

urlpatterns = [
    path('dashboard/', GPMSDashboardAPIView.as_view(), name='gpms_dashboard'),
    path('ums-lookups/', UMSLookupsAPIView.as_view(), name='gpms_ums_lookups'),
]

urlpatterns += router.urls

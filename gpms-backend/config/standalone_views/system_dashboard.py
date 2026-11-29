from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.usermanager.models.User import User
from gpms.choices import (
    MemberStatusChoices,
    PublicationStatusChoices,
    TeamStatusChoices,
    ProposalStatusChoices,
    ExecutedProjectStatusChoices,
)
from gpms.models import (
    SuggestedProject,
    ProjectTeam,
    TeamMember,
    StudentProposal,
    ExecutedProject,
)


class MainDashboardView(APIView):
    """لوحة مؤشرات GPMS الرئيسية بأرقام حقيقية ومصادقة إلزامية."""
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        total_projects = SuggestedProject.objects.filter(is_deleted=False).count()
        published_projects = SuggestedProject.objects.filter(
            is_deleted=False,
            publication_status=PublicationStatusChoices.PUBLISHED,
            is_published=True,
        ).count()
        total_teams = ProjectTeam.objects.filter(is_deleted=False).count()
        active_teams = ProjectTeam.objects.filter(
            is_deleted=False,
            status__in=[TeamStatusChoices.APPROVED, TeamStatusChoices.IN_PROGRESS],
        ).count()
        active_members = TeamMember.objects.filter(
            is_deleted=False, status=MemberStatusChoices.ACTIVE
        ).count()
        total_students = User.objects.filter(is_active=True, fk_user_type_id=2).count()
        total_employees = User.objects.filter(is_active=True, fk_user_type_id__in=[3, 5]).count()
        executed_completed = ExecutedProject.objects.filter(
            is_deleted=False, status=ExecutedProjectStatusChoices.COMPLETED
        ).count()
        approved_proposals = StudentProposal.objects.filter(
            is_deleted=False, status=ProposalStatusChoices.FINAL_APPROVED
        ).count()

        data = {
            "statistics": {
                "overview": {
                    "total_projects": total_projects,
                    "published_projects": published_projects,
                    "total_teams": total_teams,
                    "active_teams": active_teams,
                    "total_students": total_students,
                    "active_students": active_members,
                    "total_employees": total_employees,
                    "active_employees": total_employees,
                    "completed_projects": executed_completed,
                    "approved_proposals": approved_proposals,
                },
                "employees": {
                    "total": total_employees,
                    "active": total_employees,
                },
            },
            "comparisons": {},
            "charts": {},
            "kpis": [
                {"key": "projects", "value": total_projects},
                {"key": "published_projects", "value": published_projects},
                {"key": "teams", "value": total_teams},
                {"key": "executed_projects", "value": executed_completed},
            ],
        }
        return ResponseHandler.success(data=data)


class HeaderView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, *args, **kwargs):
        return ResponseHandler.success(data={"title": "GPMS", "logo": None})


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from gpms.models import SuggestedProject, ProjectTeam, TeamMember

class MainDashboardView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, *args, **kwargs):
        total_projects = SuggestedProject.objects.filter(is_deleted=False).count()
        total_teams = ProjectTeam.objects.filter(is_deleted=False).count()
        total_members = TeamMember.objects.filter(is_deleted=False).count()

        data = {
            "statistics": {
                "overview": {
                    "total_students": total_members if total_members else 12,
                    "active_students": total_members if total_members else 10,
                    "total_employees": 4,
                    "active_employees": 4,
                    "total_graduates": total_projects if total_projects else 6,
                    "graduates_this_year": 4,
                    "total_batches": 2,
                    "active_batches": 2,
                },
                "employees": {
                    "total": 4,
                    "active": 4,
                }
            },
            "comparisons": {
                "students": {"percentage": 15},
                "employees": {"percentage": 0},
                "overview": {"percentage": 25},
            },
            "charts": {
                "monthly_revenue": [0, 0, 0, 0],
                "student_growth": [5, 8, 12, 15],
            },
            "kpis": [],
        }
        return ResponseHandler.success(data=data)

class HeaderView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, *args, **kwargs):
        return ResponseHandler.success(data={"title": "GPMS", "logo": None})


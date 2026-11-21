"""
gpms/apis/dashboard.py
ظ„ظˆط­ط© طھط­ظƒظ… GPMS ظˆظ†ظ‚ط·ط© ط§ط³طھط¹ظ„ط§ظ… ط§ظ„ظ…ط±ط§ط¬ط¹ ط§ظ„ط£ظƒط§ط¯ظٹظ…ظٹط© ظ…ظ† UMS (UMSLookupsAPIView)
"""
from django.db.models import Count, Q

def _is_student_user(user) -> bool:
    """فحص إن كان المستخدم طالباً بناءً على نوع المستخدم في الكور"""
    if not user or not getattr(user, 'is_authenticated', False):
        return False
    ut_name = (getattr(getattr(user, 'fk_user_type', None), 'name_en', '') or '').lower()
    ut_id = getattr(user, 'fk_user_type_id', None)
    uname = (getattr(user, 'username', '') or '').lower()
    return ut_id == 2 or ut_name == 'student' or uname.startswith('student')

def _is_supervisor_user(user) -> bool:
    """فحص إن كان المستخدم مشرفاً أكاديمياً"""
    if not user or not getattr(user, 'is_authenticated', False):
        return False
    ut_name = (getattr(getattr(user, 'fk_user_type', None), 'name_en', '') or '').lower()
    ut_id = getattr(user, 'fk_user_type_id', None)
    uname = (getattr(user, 'username', '') or '').lower()
    return ut_id == 5 or ut_name == 'teacher' or 'supervisor' in uname

def _is_privileged_user(user) -> bool:
    """سوبريوزر أو مدير — يرى كل شيء"""
    return getattr(user, 'is_superuser', False) or getattr(user, 'is_manager', False)

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from OpenSoftCoreV41.usermanager.permissions import CorePermission
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from OpenSoftCoreV41.usermanager.models.User import User
from OpenSoftCoreV41.common.models.Branch import Organization

from gpms.models import (
    SuggestedProject,
    ProjectTeam,
    StudentProposal,
    ExecutedProject,
    TeamJoinRequest,
    TeamWithdrawalRequest,
    ContactInquiry,
    ProjectTrack)
from gpms.choices import (
    TeamStatusChoices,
    ProposalStatusChoices,
    ExecutedProjectStatusChoices,
    PublicationStatusChoices,
    JoinRequestStatusChoices,
    WithdrawalRequestStatusChoices)
from gpms.services import UMSIntegrationBridge, SettingsService

class GPMSDashboardAPIView(APIView):
    """ظ„ظˆط­ط© ظ…ط¹ظ„ظˆظ…ط§طھ ط±ط¦ظٹط³ظٹط© ظ„ظ€ GPMS ظ…ط¹ ط¥ط­طµط§ط¦ظٹط§طھ ط¯ظ‚ظٹظ‚ط© ظˆظ…ظپظ„طھط±ط© ط­ط³ط¨ ظ†ط·ط§ظ‚ ط§ظ„ظ…ط³طھط®ط¯ظ…"""
    permission_classes = [IsAuthenticated, CorePermission]

    def get(self, request):
        user = request.user
        org = getattr(user, "fk_organization", None)
        branch_ids = [org.id] if org else []
        is_central = _is_privileged_user(user)

        projects_qs = SuggestedProject.objects.filter(is_deleted=False)
        teams_qs = ProjectTeam.objects.filter(is_deleted=False)
        proposals_qs = StudentProposal.objects.filter(is_deleted=False)
        executed_qs = ExecutedProject.objects.filter(is_deleted=False)
        join_req_qs = TeamJoinRequest.objects.filter(is_deleted=False)
        withdrawal_req_qs = TeamWithdrawalRequest.objects.filter(is_deleted=False)

        if not is_central and branch_ids:
            teams_qs = teams_qs.filter(fk_branch_id__in=branch_ids)
            proposals_qs = proposals_qs.filter(fk_team__fk_branch_id__in=branch_ids)
            executed_qs = executed_qs.filter(fk_branch_id__in=branch_ids)
            join_req_qs = join_req_qs.filter(fk_team__fk_branch_id__in=branch_ids)
            withdrawal_req_qs = withdrawal_req_qs.filter(fk_team__fk_branch_id__in=branch_ids)

        # طھظˆط²ظٹط¹ ط§ظ„ظ…ط´ط§ط±ظٹط¹ ط­ط³ط¨ ط§ظ„ظ…ط³ط§ط±ط§طھ ط§ظ„ط¥ط±ط´ط§ط¯ظٹط© (ط­ظ‚ظٹظ‚ظٹ ظ…ظ† ظ‚ط§ط¹ط¯ط© ط§ظ„ط¨ظٹط§ظ†ط§طھ)
        tracks_breakdown = list(
            ProjectTrack.objects.filter(is_deleted=False)
            .annotate(
                projects_count=Count(
                    'projects',
                    filter=Q(projects__is_deleted=False)),
                published_count=Count(
                    'projects',
                    filter=Q(
                        projects__is_deleted=False,
                        projects__publication_status=PublicationStatusChoices.PUBLISHED)))
            .values('id', 'name_ar', 'name_en', 'color', 'projects_count', 'published_count')
        )

        data = {
            'user_context': {
                'user_id': user.id,
                'username': user.username,
                'full_name': UMSIntegrationBridge.format_user_name(user),
                'is_central': is_central,
                'branch_ids': branch_ids,
            },
            'projects': {
                'total': projects_qs.count(),
                'draft': projects_qs.filter(publication_status=PublicationStatusChoices.DRAFT).count(),
                'published': projects_qs.filter(
                    publication_status=PublicationStatusChoices.PUBLISHED,
                    is_published=True).count(),
                'pending_review': projects_qs.filter(
                    publication_status=PublicationStatusChoices.PENDING_REVIEW
                ).count(),
                'changes_requested': projects_qs.filter(
                    publication_status=PublicationStatusChoices.CHANGES_REQUESTED
                ).count(),
            },
            'teams': {
                'total': teams_qs.count(),
                'forming': teams_qs.filter(status=TeamStatusChoices.FORMING).count(),
                'pending_section': teams_qs.filter(status=TeamStatusChoices.PENDING_SECTION).count(),
                'pending_approval': teams_qs.filter(status=TeamStatusChoices.PENDING_APPROVAL).count(),
                'approved': teams_qs.filter(status=TeamStatusChoices.APPROVED).count(),
                'in_progress': teams_qs.filter(status=TeamStatusChoices.IN_PROGRESS).count(),
                'completed': teams_qs.filter(status=TeamStatusChoices.COMPLETED).count(),
                'rejected': teams_qs.filter(status=TeamStatusChoices.REJECTED).count(),
            },
            'proposals': {
                'total': proposals_qs.count(),
                'waiting_team_approval': proposals_qs.filter(
                    status=ProposalStatusChoices.WAITING_TEAM_APPROVAL
                ).count(),
                'pending_supervisor': proposals_qs.filter(
                    status=ProposalStatusChoices.PENDING_SUPERVISOR_REVIEW
                ).count(),
                'changes_requested': proposals_qs.filter(
                    status=ProposalStatusChoices.CHANGES_REQUESTED
                ).count(),
                'pending_head': proposals_qs.filter(
                    status=ProposalStatusChoices.PENDING_HEAD_DECISION
                ).count(),
                'final_approved': proposals_qs.filter(
                    status=ProposalStatusChoices.FINAL_APPROVED
                ).count(),
                'rejected': proposals_qs.filter(
                    status=ProposalStatusChoices.REJECTED
                ).count(),
                'blocked_team_rejected': proposals_qs.filter(
                    status=ProposalStatusChoices.BLOCKED_TEAM_REJECTED
                ).count(),
            },
            'executed_projects': {
                'total': executed_qs.count(),
                'active': executed_qs.filter(status=ExecutedProjectStatusChoices.ACTIVE).count(),
                'completed': executed_qs.filter(status=ExecutedProjectStatusChoices.COMPLETED).count(),
            },
            'pending_join_requests': join_req_qs.filter(
                status=JoinRequestStatusChoices.PENDING
            ).count(),
            'pending_withdrawal_requests': withdrawal_req_qs.filter(
                status=WithdrawalRequestStatusChoices.PENDING
            ).count(),
            'pending_inquiries': ContactInquiry.objects.filter(
                is_deleted=False, status='pending'
            ).count(),
            'tracks_breakdown': tracks_breakdown,
        }
        return ResponseHandler.success(data=data)

class UMSLookupsAPIView(APIView):
    """
    ظ†ظ‚ط·ط© ط§ط³طھط¹ظ„ط§ظ… ظ…ظˆط­ط¯ط© ظ„طھط²ظˆظٹط¯ ظˆط§ط¬ظ‡ط© GPMS ط¨ط¬ظ…ظٹط¹ ط§ظ„ظ…ط±ط§ط¬ط¹ ط§ظ„ط£ظƒط§ط¯ظٹظ…ظٹط© ظ…ظ† UMS
    (ط§ظ„ط£ظ‚ط³ط§ظ… ط§ظ„ط¹ظ„ظ…ظٹط©طŒ ط§ظ„طھط®طµطµط§طھطŒ ط§ظ„ط³ظ†ظˆط§طھ ط§ظ„ط£ظƒط§ط¯ظٹظ…ظٹط©طŒ ط§ظ„ظ…ط´ط±ظپظٹظ† ط§ظ„ظ…ط¤ظ‡ظ„ظٹظ†طŒ ط§ظ„ط·ظ„ط§ط¨طŒ ظˆظ…ظ„ظپ ط§ظ„ظ…ط³طھط®ط¯ظ… ط§ظ„ط­ط§ظ„ظٹ)
    ط¯ظˆظ† ط£ظٹ ظ‚ظٹظ… ط«ط§ط¨طھط© (Hardcoded IDs) ظپظٹ ط§ظ„ظˆط§ط¬ظ‡ط© ط§ظ„ط£ظ…ط§ظ…ظٹط©.
    """
    permission_classes = [IsAuthenticated, CorePermission]

    def get(self, request):
        user = request.user
        is_central = _is_privileged_user(user)
        student_dto = UMSIntegrationBridge.get_student_by_user(user)
        employee_dto = UMSIntegrationBridge.get_employee_by_user(user)

        sections = list(UMSIntegrationBridge.get_sections_map().values())
        specializations = list(UMSIntegrationBridge.get_specializations_map().values())
        academic_years = [
            {'id': k, 'label': v}
            for k, v in sorted(UMSIntegrationBridge.get_academic_years_map().items(), reverse=True)
        ]

        # ط¬ظ„ط¨ ط§ظ„ظ…ط´ط±ظپظٹظ† ط§ظ„ظ…ط¤ظ‡ظ„ظٹظ† ظ…ظ† ط­ط³ط§ط¨ط§طھ ط§ظ„ظ…ط´ط±ظپظٹظ†/ط§ظ„ط£ظƒط§ط¯ظٹظ…ظٹظٹظ†
        supervisor_users = User.objects.filter(is_active=True).order_by('id')
        supervisors = []
        students = []
        for u in supervisor_users:
            emp = UMSIntegrationBridge.get_employee_by_user(u)
            if emp and emp.is_supervisor_eligible:
                supervisors.append({
                    'employee_id': emp.employee_id,
                    'user_id': emp.user_id,
                    'username': emp.username,
                    'full_name_ar': emp.full_name_ar,
                    'section_id': emp.section_id,
                    'section_name': emp.section_name,
                    'is_department_head': emp.is_department_head,
                })
            stu = UMSIntegrationBridge.get_student_by_user(u)
            if stu:
                students.append({
                    'student_id': stu.student_id,
                    'user_id': stu.user_id,
                    'username': stu.username,
                    'full_name_ar': stu.full_name_ar,
                    'academic_no': stu.academic_no,
                    'student_batch_id': stu.student_batch_id,
                    'section_id': stu.section_id,
                    'section_name': stu.section_name,
                    'specialization_id': stu.specialization_id,
                    'specialization_name': stu.specialization_name,
                    'level_number': stu.level_number,
                    'status_label': stu.status_label,
                    'is_eligible': stu.is_eligible_status,
                })

        return ResponseHandler.success(
            data={
                'current_user': {
                    'id': user.id,
                    'username': user.username,
                    'full_name_ar': UMSIntegrationBridge.format_user_name(user),
                    'is_central': is_central,
                    'student_profile': {
                        'student_id': student_dto.student_id,
                        'full_name_ar': student_dto.full_name_ar,
                        'academic_no': student_dto.academic_no,
                        'student_batch_id': student_dto.student_batch_id,
                        'branch_id': student_dto.branch_id,
                        'branch_name': student_dto.branch_name,
                        'section_id': student_dto.section_id,
                        'section_name': student_dto.section_name,
                        'specialization_id': student_dto.specialization_id,
                        'specialization_name': student_dto.specialization_name,
                        'level_number': student_dto.level_number,
                        'status_label': student_dto.status_label,
                        'is_eligible': student_dto.is_eligible_status,
                    } if student_dto else None,
                    'employee_profile': {
                        'employee_id': employee_dto.employee_id,
                        'full_name_ar': employee_dto.full_name_ar,
                        'section_id': employee_dto.section_id,
                        'section_name': employee_dto.section_name,
                        'is_supervisor_eligible': employee_dto.is_supervisor_eligible,
                        'is_department_head': employee_dto.is_department_head,
                        'headed_section_ids': employee_dto.headed_section_ids,
                    } if employee_dto else None,
                },
                'policies': {
                    'proposal_max_file_size_mb': SettingsService.get_proposal_max_file_size_mb(),
                    'withdrawal_window_days': SettingsService.get_withdrawal_window_days(),
                    'withdrawal_lock_phase_order': SettingsService.get_withdrawal_lock_phase_order(),
                    'current_academic_year_id': SettingsService.get_current_academic_year_id(),
                },
                'sections': sections,
                'specializations': specializations,
                'academic_years': academic_years,
                'supervisors': supervisors,
                'students': students,
                'branches': list(
                    Organization.objects.filter(is_deleted=False)
                    .order_by('id')
                    .values('id', 'name_ar', 'name_en', 'company_level', 'fk_parent_organization_id')
                ),
            }
        )

